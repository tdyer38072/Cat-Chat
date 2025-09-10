"""
MoltenMacro FireLane - Professional Macro Recording & Automation
One-time purchase: $29.99 - Lifetime license
Excel-style macro system for any application
"""

import json
import time
import threading
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import pickle
import base64
import hashlib

# Macro recording/playback
import pyautogui
import keyboard
import mouse
from PIL import ImageGrab, Image
import cv2
import numpy as np
import win32gui
import win32con
import win32api

# Excel-style macro features
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

logger = logging.getLogger(__name__)

# Configure pyautogui for reliable automation
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

@dataclass
class MacroAction:
    """Individual macro action - Excel VBA inspired"""
    timestamp: float
    action_type: str  # 'click', 'key', 'type', 'scroll', 'wait', 'window'
    coordinates: Optional[Tuple[int, int]] = None
    key_combination: Optional[str] = None
    text: Optional[str] = None
    scroll_direction: Optional[str] = None
    scroll_amount: Optional[int] = None
    wait_duration: Optional[float] = None
    window_title: Optional[str] = None
    relative_to_window: bool = True
    verification_image: Optional[str] = None

@dataclass
class MacroMetadata:
    """Macro metadata - Excel workbook style"""
    name: str
    description: str
    created_by: str
    created_date: datetime
    last_modified: datetime
    version: str
    category: str
    tags: List[str]
    estimated_duration: float
    action_count: int
    compatibility: List[str]  # Windows versions, applications
    hotkey: Optional[str] = None

class WindowManager:
    """Manage window contexts for reliable macro playback"""
    
    @staticmethod
    def get_active_window() -> Dict[str, Any]:
        """Get active window information"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(hwnd)
            rect = win32gui.GetWindowRect(hwnd)
            
            return {
                'hwnd': hwnd,
                'title': window_title,
                'rect': rect,
                'position': (rect[0], rect[1]),
                'size': (rect[2] - rect[0], rect[3] - rect[1])
            }
        except:
            return {'hwnd': None, 'title': '', 'rect': (0, 0, 0, 0)}
    
    @staticmethod
    def focus_window(window_title: str) -> bool:
        """Focus specific window by title"""
        try:
            def enum_windows_callback(hwnd, windows):
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if window_title.lower() in title.lower():
                        windows.append((hwnd, title))
                return True
            
            windows = []
            win32gui.EnumWindows(enum_windows_callback, windows)
            
            if windows:
                hwnd = windows[0][0]
                win32gui.SetForegroundWindow(hwnd)
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                time.sleep(0.5)
                return True
            return False
        except:
            return False

class MoltenMacroRecorder:
    """Excel VBA-style macro recorder"""
    
    def __init__(self):
        self.is_recording = False
        self.actions: List[MacroAction] = []
        self.start_time = None
        self.start_window = None
        self.mouse_listeners = []
        self.keyboard_listeners = []
        
        # Recording settings
        self.record_mouse_movement = False  # Like Excel, focus on clicks
        self.smart_timing = True
        self.relative_coordinates = True
        
        # Output directory
        self.macros_dir = Path("output/macros")
        self.macros_dir.mkdir(parents=True, exist_ok=True)
    
    def start_recording(self, name: str, description: str = "") -> str:
        """Start macro recording session"""
        if self.is_recording:
            raise ValueError("Recording already in progress")
        
        # Reset state
        self.actions = []
        self.start_time = time.time()
        self.start_window = WindowManager.get_active_window()
        
        # Create session ID
        session_id = f"macro_{int(time.time())}_{hashlib.md5(name.encode()).hexdigest()[:8]}"
        
        # Set up listeners
        self._setup_event_listeners()
        
        self.is_recording = True
        logger.info(f"🎬 Started recording macro: {name}")
        
        return session_id
    
    def stop_recording(self, session_id: str, metadata: MacroMetadata) -> str:
        """Stop recording and save macro"""
        if not self.is_recording:
            raise ValueError("No recording in progress")
        
        self.is_recording = False
        self._cleanup_listeners()
        
        # Calculate total duration
        total_duration = time.time() - self.start_time if self.start_time else 0
        
        # Update metadata
        metadata.estimated_duration = total_duration
        metadata.action_count = len(self.actions)
        metadata.last_modified = datetime.now()
        
        # Optimize actions (Excel-style)
        optimized_actions = self._optimize_actions()
        
        # Save macro
        macro_file = self._save_macro(session_id, metadata, optimized_actions)
        
        logger.info(f"⏹️ Stopped recording. Saved {len(optimized_actions)} actions to {macro_file}")
        return macro_file
    
    def _setup_event_listeners(self):
        """Set up mouse and keyboard event listeners"""
        # Mouse events
        mouse.on_click(self._on_mouse_click)
        mouse.on_scroll(self._on_mouse_scroll)
        
        # Keyboard events
        keyboard.on_press(self._on_key_press)
        
    def _cleanup_listeners(self):
        """Clean up event listeners"""
        try:
            mouse.unhook_all()
            keyboard.unhook_all()
        except:
            pass
    
    def _on_mouse_click(self, x: int, y: int, button: str, pressed: bool):
        """Handle mouse click events"""
        if not self.is_recording or not pressed:
            return
        
        # Get current window for relative coordinates
        current_window = WindowManager.get_active_window()
        
        # Calculate relative coordinates if enabled
        if self.relative_coordinates and current_window['hwnd']:
            rect = current_window['rect']
            rel_x = x - rect[0]
            rel_y = y - rect[1]
            coordinates = (rel_x, rel_y)
        else:
            coordinates = (x, y)
        
        action = MacroAction(
            timestamp=time.time() - self.start_time,
            action_type='click',
            coordinates=coordinates,
            window_title=current_window['title'],
            relative_to_window=self.relative_coordinates
        )
        
        self.actions.append(action)
        logger.debug(f"Recorded click at {coordinates} in window: {current_window['title'][:30]}")
    
    def _on_mouse_scroll(self, x: int, y: int, delta: int):
        """Handle mouse scroll events"""
        if not self.is_recording:
            return
        
        current_window = WindowManager.get_active_window()
        
        action = MacroAction(
            timestamp=time.time() - self.start_time,
            action_type='scroll',
            coordinates=(x, y),
            scroll_direction='up' if delta > 0 else 'down',
            scroll_amount=abs(delta),
            window_title=current_window['title'],
            relative_to_window=self.relative_coordinates
        )
        
        self.actions.append(action)
        logger.debug(f"Recorded scroll {action.scroll_direction} at ({x}, {y})")
    
    def _on_key_press(self, event):
        """Handle keyboard events"""
        if not self.is_recording:
            return
        
        # Skip if recording hotkeys
        if event.name in ['f9', 'f10', 'esc']:  # Common stop recording keys
            return
        
        current_window = WindowManager.get_active_window()
        
        # Handle special key combinations
        if hasattr(event, 'modifiers') and event.modifiers:
            key_combo = '+'.join(event.modifiers) + '+' + event.name
        else:
            key_combo = event.name
        
        # Detect if it's typing text vs. key command
        if len(event.name) == 1 and event.name.isalnum():
            action_type = 'type'
            text = event.name
            key_combination = None
        else:
            action_type = 'key'
            text = None
            key_combination = key_combo
        
        action = MacroAction(
            timestamp=time.time() - self.start_time,
            action_type=action_type,
            text=text,
            key_combination=key_combination,
            window_title=current_window['title']
        )
        
        self.actions.append(action)
        logger.debug(f"Recorded {action_type}: {text or key_combination}")
    
    def _optimize_actions(self) -> List[MacroAction]:
        """Optimize recorded actions (Excel VBA style)"""
        if not self.actions:
            return []
        
        optimized = []
        i = 0
        
        while i < len(self.actions):
            action = self.actions[i]
            
            # Combine consecutive typing into single text action
            if action.action_type == 'type':
                combined_text = action.text or ''
                j = i + 1
                
                # Look ahead for more typing
                while j < len(self.actions) and self.actions[j].action_type == 'type':
                    combined_text += self.actions[j].text or ''
                    j += 1
                
                if len(combined_text) > 1:
                    # Create combined action
                    optimized_action = MacroAction(
                        timestamp=action.timestamp,
                        action_type='type',
                        text=combined_text,
                        window_title=action.window_title
                    )
                    optimized.append(optimized_action)
                    i = j
                else:
                    optimized.append(action)
                    i += 1
            
            # Add smart waits (Excel-style)
            elif action.action_type == 'click':
                optimized.append(action)
                
                # Add intelligent wait if next action is delayed
                if i + 1 < len(self.actions):
                    next_action = self.actions[i + 1]
                    time_gap = next_action.timestamp - action.timestamp
                    
                    if time_gap > 1.0:  # More than 1 second delay
                        wait_action = MacroAction(
                            timestamp=action.timestamp + 0.1,
                            action_type='wait',
                            wait_duration=min(time_gap * 0.8, 3.0)  # Cap at 3 seconds
                        )
                        optimized.append(wait_action)
                
                i += 1
            
            else:
                optimized.append(action)
                i += 1
        
        return optimized
    
    def _save_macro(self, session_id: str, metadata: MacroMetadata, actions: List[MacroAction]) -> str:
        """Save macro to file (Excel workbook style)"""
        filename = f"{session_id}_{metadata.name.replace(' ', '_')}.macro"
        filepath = self.macros_dir / filename
        
        # Create macro data structure
        macro_data = {
            'version': '1.0',
            'metadata': asdict(metadata),
            'actions': [asdict(action) for action in actions],
            'recording_info': {
                'start_window': self.start_window,
                'total_duration': metadata.estimated_duration,
                'created_timestamp': datetime.now().isoformat()
            }
        }
        
        # Convert datetime objects to strings for JSON serialization
        if 'created_date' in macro_data['metadata']:
            macro_data['metadata']['created_date'] = metadata.created_date.isoformat()
        if 'last_modified' in macro_data['metadata']:
            macro_data['metadata']['last_modified'] = metadata.last_modified.isoformat()
        
        # Save as JSON for readability and Python script export
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(macro_data, f, indent=2, ensure_ascii=False)
        
        # Also save as executable Python script
        self._export_as_python_script(filepath.with_suffix('.py'), macro_data)
        
        return str(filepath)
    
    def _export_as_python_script(self, filepath: Path, macro_data: Dict[str, Any]):
        """Export macro as executable Python script"""
        script_content = f'''#!/usr/bin/env python3
"""
Auto-generated macro script: {macro_data['metadata']['name']}
Created: {macro_data['metadata']['created_date']}
Description: {macro_data['metadata']['description']}

Generated by MoltenMacro Pro - CAT CHAT FireLane
"""

import time
import pyautogui
import sys
from pathlib import Path

# Configure pyautogui
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

def run_macro():
    """Execute the recorded macro"""
    print("🎮 Starting macro execution...")
    print("Press Ctrl+C to stop at any time")
    
    try:
'''
        
        # Add actions to script
        for i, action_dict in enumerate(macro_data['actions']):
            action_type = action_dict['action_type']
            
            if action_type == 'click':
                coords = action_dict['coordinates']
                script_content += f'        # Action {i+1}: Click\n'
                script_content += f'        pyautogui.click({coords[0]}, {coords[1]})\n'
                
            elif action_type == 'type':
                text = action_dict['text'].replace("'", "\\'")
                script_content += f'        # Action {i+1}: Type text\n'
                script_content += f'        pyautogui.write("{text}")\n'
                
            elif action_type == 'key':
                key = action_dict['key_combination']
                script_content += f'        # Action {i+1}: Key press\n'
                script_content += f'        pyautogui.press("{key}")\n'
                
            elif action_type == 'scroll':
                coords = action_dict['coordinates']
                amount = action_dict['scroll_amount']
                direction = action_dict['scroll_direction']
                scroll_value = amount if direction == 'up' else -amount
                script_content += f'        # Action {i+1}: Scroll\n'
                script_content += f'        pyautogui.scroll({scroll_value}, {coords[0]}, {coords[1]})\n'
                
            elif action_type == 'wait':
                duration = action_dict['wait_duration']
                script_content += f'        # Action {i+1}: Wait\n'
                script_content += f'        time.sleep({duration:.2f})\n'
            
            script_content += '\n'
        
        script_content += '''        
        print("✅ Macro execution completed successfully")
        
    except KeyboardInterrupt:
        print("⏹️ Macro execution stopped by user")
    except Exception as e:
        print(f"❌ Macro execution failed: {e}")

if __name__ == "__main__":
    # Optional: Add command line arguments for repeat count
    repeat_count = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    
    for i in range(repeat_count):
        if repeat_count > 1:
            print(f"🔄 Execution {i+1}/{repeat_count}")
        
        run_macro()
        
        if i < repeat_count - 1:
            print("⏳ Waiting 2 seconds before next execution...")
            time.sleep(2)
    
    print("🏁 All executions completed")
'''
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(script_content)

class MoltenMacroPlayer:
    """Excel VBA-style macro player"""
    
    def __init__(self):
        self.is_playing = False
        self.current_macro = None
        self.stop_on_error = True
        self.speed_multiplier = 1.2  # Faster than recorded (Excel style)
        
    def load_macro(self, filepath: str) -> Dict[str, Any]:
        """Load macro from file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            macro_data = json.load(f)
        
        # Convert string dates back to datetime objects
        if 'created_date' in macro_data['metadata']:
            macro_data['metadata']['created_date'] = datetime.fromisoformat(macro_data['metadata']['created_date'])
        if 'last_modified' in macro_data['metadata']:
            macro_data['metadata']['last_modified'] = datetime.fromisoformat(macro_data['metadata']['last_modified'])
        
        self.current_macro = macro_data
        logger.info(f"📁 Loaded macro: {macro_data['metadata']['name']}")
        
        return macro_data
    
    def play_macro(self, repeat_count: int = 1, delay_between: float = 1.0) -> Dict[str, Any]:
        """Play loaded macro with Excel-style optimization"""
        if not self.current_macro:
            raise ValueError("No macro loaded")
        
        results = {
            'success': True,
            'completed_iterations': 0,
            'failed_actions': [],
            'total_time': 0,
            'performance_stats': {
                'actions_executed': 0,
                'average_action_time': 0,
                'speed_improvement': 0
            }
        }
        
        start_time = time.time()
        
        try:
            for iteration in range(repeat_count):
                logger.info(f"🎮 Playing macro iteration {iteration + 1}/{repeat_count}")
                
                iteration_result = self._play_single_iteration()
                
                if not iteration_result['success']:
                    results['failed_actions'].extend(iteration_result['failed_actions'])
                    
                    if self.stop_on_error:
                        logger.error("⏹️ Stopping on error as configured")
                        break
                
                results['completed_iterations'] += 1
                results['performance_stats']['actions_executed'] += iteration_result['actions_executed']
                
                # Delay between iterations
                if iteration < repeat_count - 1:
                    time.sleep(delay_between)
        
        except KeyboardInterrupt:
            logger.info("⏹️ Macro playback interrupted by user")
            results['success'] = False
        except Exception as e:
            logger.error(f"❌ Macro playback failed: {e}")
            results['success'] = False
        
        # Calculate performance stats
        total_time = time.time() - start_time
        results['total_time'] = total_time
        
        if results['performance_stats']['actions_executed'] > 0:
            results['performance_stats']['average_action_time'] = total_time / results['performance_stats']['actions_executed']
            
            # Calculate speed improvement vs recorded time
            recorded_time = self.current_macro['metadata']['estimated_duration']
            if recorded_time > 0:
                results['performance_stats']['speed_improvement'] = (recorded_time - total_time) / recorded_time * 100
        
        return results
    
    def _play_single_iteration(self) -> Dict[str, Any]:
        """Play single macro iteration"""
        results = {
            'success': True,
            'failed_actions': [],
            'actions_executed': 0
        }
        
        actions = self.current_macro['actions']
        
        # Focus starting window if possible
        start_window = self.current_macro.get('recording_info', {}).get('start_window')
        if start_window and start_window.get('title'):
            WindowManager.focus_window(start_window['title'])
            time.sleep(0.5)
        
        previous_timestamp = 0
        
        for i, action_dict in enumerate(actions):
            try:
                # Calculate timing (Excel-style optimization)
                current_timestamp = action_dict['timestamp']
                wait_time = (current_timestamp - previous_timestamp) / self.speed_multiplier
                wait_time = max(0.05, min(wait_time, 2.0))  # Clamp between 50ms and 2s
                
                if i > 0:  # Don't wait before first action
                    time.sleep(wait_time)
                
                # Execute action
                self._execute_action(action_dict)
                results['actions_executed'] += 1
                previous_timestamp = current_timestamp
                
            except Exception as e:
                error_info = {
                    'action_index': i,
                    'action': action_dict,
                    'error': str(e)
                }
                results['failed_actions'].append(error_info)
                logger.warning(f"Action {i} failed: {e}")
                
                if self.stop_on_error:
                    results['success'] = False
                    break
        
        return results
    
    def _execute_action(self, action_dict: Dict[str, Any]):
        """Execute individual macro action"""
        action_type = action_dict['action_type']
        
        if action_type == 'click':
            coords = action_dict['coordinates']
            
            # Handle relative coordinates
            if action_dict.get('relative_to_window') and action_dict.get('window_title'):
                current_window = WindowManager.get_active_window()
                if current_window['hwnd']:
                    rect = current_window['rect']
                    abs_x = rect[0] + coords[0]
                    abs_y = rect[1] + coords[1]
                    coords = (abs_x, abs_y)
            
            pyautogui.click(coords[0], coords[1])
            
        elif action_type == 'type':
            text = action_dict['text']
            pyautogui.write(text, interval=0.01)  # Fast typing like Excel
            
        elif action_type == 'key':
            key_combo = action_dict['key_combination']
            
            # Handle key combinations
            if '+' in key_combo:
                keys = key_combo.split('+')
                pyautogui.hotkey(*keys)
            else:
                pyautogui.press(key_combo)
            
        elif action_type == 'scroll':
            coords = action_dict['coordinates']
            direction = action_dict['scroll_direction']
            amount = action_dict['scroll_amount']
            
            scroll_value = amount if direction == 'up' else -amount
            pyautogui.scroll(scroll_value, coords[0], coords[1])
            
        elif action_type == 'wait':
            duration = action_dict['wait_duration']
            time.sleep(duration)

class MoltenMacroFireLane:
    """Complete FireLane for Excel-style macro automation"""
    
    def __init__(self):
        self.recorder = MoltenMacroRecorder()
        self.player = MoltenMacroPlayer()
        
        self.lane_info = {
            'id': 'molten_macro',
            'name': 'MoltenMacro Pro',
            'price': 29.99,
            'license': 'lifetime',
            'category': 'automation',
            'description': 'Excel-style macro recording & automation for any application',
            'features': [
                '🎬 Professional macro recording (Excel VBA style)',
                '⚡ Optimized playback with smart timing',
                '🎯 Window-relative coordinate recording',
                '📝 Automatic action optimization and grouping',
                '💾 Multiple export formats (.macro, .py script)',
                '🔄 Bulk execution with repeat control',
                '⏹️ Stop-on-error reliability (Excel style)',
                '🚀 Faster-than-recorded playback',
                '📊 Performance analytics and timing',
                '🔧 Chat-assisted macro refinement'
            ]
        }
    
    def get_firelane_config(self) -> Dict[str, Any]:
        """Get FireLane configuration for CAT CHAT"""
        return {
            'lane_id': 'molten_macro',
            'name': 'MoltenMacro Pro',
            'description': 'Excel-style macro recording & automation for any application',
            'category': 'Automation',
            'price': 29.99,
            'license_type': 'lifetime',
            'container_required': False,  # Runs locally
            'form_fields': [
                {
                    'id': 'action_type',
                    'label': 'What would you like to do?',
                    'type': 'select',
                    'options': [
                        {'value': 'record_new', 'label': '🎬 Record New Macro'},
                        {'value': 'play_existing', 'label': '▶️ Play Existing Macro'},
                        {'value': 'test_macro', 'label': '🧪 Test/Debug Macro'},
                        {'value': 'bulk_execute', 'label': '🚀 Bulk Execute Multiple'},
                        {'value': 'export_script', 'label': '📄 Export as Python Script'}
                    ],
                    'required': True
                },
                {
                    'id': 'macro_name',
                    'label': 'Macro Name',
                    'type': 'text',
                    'placeholder': 'e.g., "Daily Data Entry"',
                    'required': True,
                    'show_when': 'action_type=record_new'
                },
                {
                    'id': 'macro_description',
                    'label': 'Description',
                    'type': 'textarea',
                    'placeholder': 'Describe what this macro automates...',
                    'show_when': 'action_type=record_new'
                },
                {
                    'id': 'macro_category',
                    'label': 'Category',
                    'type': 'select',
                    'options': [
                        {'value': 'data_entry', 'label': '📊 Data Entry'},
                        {'value': 'email', 'label': '📧 Email Processing'},
                        {'value': 'file_management', 'label': '📁 File Management'},
                        {'value': 'web_automation', 'label': '🌐 Web Automation'},
                        {'value': 'application', 'label': '💻 Application Workflow'},
                        {'value': 'other', 'label': '🔧 Other'}
                    ],
                    'default': 'other',
                    'show_when': 'action_type=record_new'
                },
                {
                    'id': 'existing_macro',
                    'label': 'Select Macro',
                    'type': 'select',
                    'options': 'dynamic:get_user_macros',
                    'required': True,
                    'show_when': 'action_type=play_existing,test_macro,export_script'
                },
                {
                    'id': 'repeat_count',
                    'label': 'How many times to execute?',
                    'type': 'number',
                    'default': 1,
                    'min': 1,
                    'max': 100,
                    'show_when': 'action_type=play_existing,bulk_execute'
                },
                {
                    'id': 'delay_between',
                    'label': 'Delay between executions (seconds)',
                    'type': 'number',
                    'default': 1,
                    'min': 0,
                    'max': 30,
                    'step': 0.5,
                    'show_when': 'action_type=play_existing,bulk_execute'
                },
                {
                    'id': 'speed_multiplier',
                    'label': 'Playback Speed',
                    'type': 'select',
                    'options': [
                        {'value': '0.5', 'label': '🐌 50% (Slower)'},
                        {'value': '1.0', 'label': '📼 100% (Recorded Speed)'},
                        {'value': '1.2', 'label': '⚡ 120% (Recommended)'},
                        {'value': '1.5', 'label': '🚀 150% (Fast)'},
                        {'value': '2.0', 'label': '💨 200% (Very Fast)'}
                    ],
                    'default': '1.2',
                    'show_when': 'action_type=play_existing,test_macro'
                },
                {
                    'id': 'test_actions_only',
                    'label': 'Number of actions to test (0 = all)',
                    'type': 'number',
                    'default': 5,
                    'min': 0,
                    'max': 50,
                    'show_when': 'action_type=test_macro'
                }
            ],
            'chat_prompts': [
                "Help me record a macro for copying data between applications",
                "I want to automate my email filing process",
                "Create a macro for repetitive data entry tasks",
                "Help me optimize this macro to run faster",
                "I need to modify my macro to loop through all rows"
            ]
        }
    
    def execute_firelane(self, form_data: Dict[str, Any], chat_context: str = "") -> Dict[str, Any]:
        """Execute the macro FireLane"""
        action_type = form_data.get('action_type')
        
        try:
            if action_type == 'record_new':
                return self._handle_record_new(form_data, chat_context)
            elif action_type == 'play_existing':
                return self._handle_play_existing(form_data)
            elif action_type == 'test_macro':
                return self._handle_test_macro(form_data)
            elif action_type == 'bulk_execute':
                return self._handle_bulk_execute(form_data)
            elif action_type == 'export_script':
                return self._handle_export_script(form_data)
            else:
                return {'success': False, 'error': 'Invalid action type'}
                
        except Exception as e:
            logger.error(f"MoltenMacro execution failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'suggestion': 'Try testing your macro with fewer actions first'
            }
    
    def _handle_record_new(self, form_data: Dict[str, Any], chat_context: str) -> Dict[str, Any]:
        """Handle new macro recording"""
        name = form_data.get('macro_name', 'Untitled Macro')
        description = form_data.get('macro_description', '')
        category = form_data.get('macro_category', 'other')
        
        if chat_context:
            description += f"\n\nChat Context: {chat_context}"
        
        return {
            'success': True,
            'action': 'start_recording',
            'recording_config': {
                'name': name,
                'description': description,
                'category': category
            },
            'instructions': [
                f"🎬 Ready to record macro: {name}",
                "",
                "📋 Recording Instructions (Excel VBA Style):",
                "1. Click 'Start Recording' below",
                "2. Perform your workflow naturally in the target application",
                "3. Click 'Stop Recording' when complete",
                "",
                "💡 Recording Tips:",
                "• Work at normal speed - playback will be optimized",
                "• Focus on clicks and key presses (movement is ignored)",
                "• Use relative coordinates for window portability",
                "• Actions will be automatically grouped and optimized",
                "",
                "🎯 What's Captured:",
                "• Mouse clicks (with window-relative coordinates)",
                "• Keyboard input and shortcuts",
                "• Scroll actions",
                "• Smart timing between actions",
                "",
                "⏹️ Stop Recording: Press ESC or click Stop button"
            ],
            'recording_overlay': {
                'show': True,
                'buttons': ['Start Recording', 'Stop Recording', 'Cancel'],
                'hotkeys': {'stop': 'ESC', 'pause': 'F9'}
            },
            'next_actions': [
                {'type': 'button', 'label': '🎬 Start Recording', 'action': 'begin_macro_recording'},
                {'type': 'button', 'label': '❌ Cancel', 'action': 'cancel_recording'}
            ]
        }
    
    def _handle_play_existing(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle playing existing macro"""
        macro_id = form_data.get('existing_macro')
        repeat_count = int(form_data.get('repeat_count', 1))
        delay = float(form_data.get('delay_between', 1.0))
        speed = float(form_data.get('speed_multiplier', 1.2))
        
        # Load macro info
        macro_path = self.recorder.macros_dir / f"{macro_id}.macro"
        if not macro_path.exists():
            return {'success': False, 'error': 'Macro not found'}
        
        macro_data = self.player.load_macro(str(macro_path))
        self.player.speed_multiplier = speed
        
        estimated_time = (macro_data['metadata']['estimated_duration'] / speed) * repeat_count
        estimated_time += (delay * (repeat_count - 1))
        
        return {
            'success': True,
            'action': 'execute_macro',
            'macro_info': {
                'name': macro_data['metadata']['name'],
                'description': macro_data['metadata']['description'],
                'actions_count': macro_data['metadata']['action_count'],
                'estimated_duration': macro_data['metadata']['estimated_duration'],
                'category': macro_data['metadata']['category'],
                'repeat_count': repeat_count,
                'speed_multiplier': speed,
                'total_estimated_time': estimated_time
            },
            'instructions': [
                f"▶️ Ready to execute: {macro_data['metadata']['name']}",
                f"📊 Category: {macro_data['metadata']['category']}",
                f"🔄 Will repeat {repeat_count} time(s) at {speed*100:.0f}% speed",
                f"⏱️ Estimated total time: {estimated_time:.1f} seconds",
                "",
                "⚠️ Excel-Style Execution Rules:",
                "• Don't move mouse during execution",
                "• Keep target applications open and focused",
                "• Press ESC for emergency stop",
                "• Execution will be faster than recorded speed",
                "• Stop-on-error is enabled for reliability"
            ],
            'execution_overlay': {
                'show': True,
                'progress_bar': True,
                'current_action_display': True,
                'emergency_stop': 'ESC'
            },
            'next_actions': [
                {'type': 'button', 'label': '▶️ Execute Macro', 'action': 'run_macro'},
                {'type': 'button', 'label': '🧪 Test First 5 Actions', 'action': 'test_macro_first'},
                {'type': 'button', 'label': '❌ Cancel', 'action': 'cancel_execution'}
            ]
        }
    
    def _handle_test_macro(self, form_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle macro testing/debugging"""
        macro_id = form_data.get('existing_macro')
        test_count = int(form_data.get('test_actions_only', 5))
        speed = float(form_data.get('speed_multiplier', 1.0))  # Slower for testing
        
        macro_path = self.recorder.macros_dir / f"{macro_id}.macro"
        if not macro_path.exists():
            return {'success': False, 'error': 'Macro not found'}
        
        macro_data = self.player.load_macro(str(macro_path))
        
        return {
            'success': True,
            'action': 'test_macro',
            'test_config': {
                'macro_name': macro_data['metadata']['name'],
                'total_actions': macro_data['metadata']['action_count'],
                'test_actions': test_count if test_count > 0 else macro_data['metadata']['action_count'],
                'speed_multiplier': speed
            },
            'instructions': [
                f"🧪 Testing macro: {macro_data['metadata']['name']}",
                f"🎯 Will execute {test_count if test_count > 0 else 'all'} actions",
                f"⚡ Speed: {speed*100:.0f}% of recorded speed",
                "",
                "🔍 Test Mode Features:",
                "• Detailed action-by-action feedback",
                "• Pause between actions for verification",
                "• Error reporting with action details",
                "• Safe execution environment",
                "",
                "💡 Use testing to:",
                "• Verify macro works correctly",
                "• Debug problematic actions",
                "• Check compatibility with current setup"
            ],
            'next_actions': [
                {'type': 'button', 'label': '🧪 Start Test', 'action': 'run_test'},
                {'type': 'button', 'label': '📊 Analyze Actions', 'action': 'analyze_macro'},
                {'type': 'button', 'label': '❌ Cancel', 'action': 'cancel_test'}
            ]
        }
    
    def get_user_macros(self) -> List[Dict[str, Any]]:
        """Get list of user's saved macros"""
        macros = []
        
        for macro_file in self.recorder.macros_dir.glob("*.macro"):
            try:
                with open(macro_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                macros.append({
                    'id': macro_file.stem,
                    'name': data['metadata']['name'],
                    'description': data['metadata']['description'],
                    'category': data['metadata']['category'],
                    'created_date': data['metadata']['created_date'],
                    'actions_count': data['metadata']['action_count'],
                    'estimated_duration': data['metadata']['estimated_duration']
                })
                
            except Exception as e:
                logger.warning(f"Failed to load macro {macro_file}: {e}")
        
        return sorted(macros, key=lambda x: x['created_date'], reverse=True)

# FireLane integration
def get_firelane_instance():
    """Get MoltenMacro FireLane instance for CAT CHAT"""
    return MoltenMacroFireLane()

# Export for CAT CHAT plugin system
__all__ = ['MoltenMacroFireLane', 'get_firelane_instance']
