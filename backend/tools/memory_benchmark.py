#!/usr/bin/env python3
"""
CAT CHAT Memory System Benchmark Tool
Purpose: Comprehensive testing and validation of enhanced memory capabilities
"""

import time
import random
import json
import logging
import sys
from pathlib import Path
from typing import Dict, List

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from enhanced_memory_manager import EnhancedMemoryManager
from enhanced_vector_memory import EnhancedVectorMemory

class MemoryBenchmark:
    """Comprehensive memory system benchmark"""
    
    def __init__(self):
        self.results = {}
        self.test_data = []
        self._generate_test_data()
    
    def _generate_test_data(self):
        """Generate realistic test data"""
        
        # Coding questions and responses
        coding_data = [
            ("How do I create a Python function?", "def function_name(parameters): return value"),
            ("What's the difference between list and tuple?", "Lists are mutable, tuples are immutable"),
            ("How to handle exceptions in Python?", "Use try-except blocks to catch and handle errors"),
            ("Explain object-oriented programming", "OOP uses classes and objects to organize code"),
            ("What is a lambda function?", "Anonymous function defined with lambda keyword")
        ]
        
        # Problem-solving scenarios
        problem_data = [
            ("My code has a syntax error", "Check for missing colons, parentheses, or indentation"),
            ("Database connection failed", "Verify credentials, network, and database status"),
            ("API returns 404 error", "Check URL endpoint and ensure resource exists"),
            ("Memory usage is too high", "Profile code and optimize data structures"),
            ("Import module not found", "Install package with pip or check PYTHONPATH")
        ]
        
        # Learning conversations
        learning_data = [
            ("What is machine learning?", "ML is training algorithms to learn patterns from data"),
            ("Explain neural networks", "Networks of connected nodes that process information"),
            ("What is deep learning?", "ML using neural networks with multiple layers"),
            ("How does reinforcement learning work?", "Agent learns through rewards and punishments"),
            ("What is natural language processing?", "AI that understands and generates human language")
        ]
        
        # User preferences
        preference_data = [
            ("I prefer dark themes", "Noted: User likes dark color schemes"),
            ("I work with React mostly", "User preference: React development"),
            ("I need detailed explanations", "User style: Comprehensive responses"),
            ("Keep responses concise", "User style: Brief, direct answers"),
            ("I'm a beginner programmer", "User level: Beginner programming skills")
        ]
        
        self.test_data = coding_data + problem_data + learning_data + preference_data
    
    def run_full_benchmark(self) -> Dict:
        """Run comprehensive benchmark suite"""
        print("🧠 CAT CHAT Memory System Benchmark")
        print("=" * 50)
        
        results = {}
        
        # Test 1: Basic Memory Operations
        print("📝 Testing basic memory operations...")
        results['basic_operations'] = self._test_basic_operations()
        
        # Test 2: Vector Memory Performance
        print("🔍 Testing vector memory performance...")
        results['vector_performance'] = self._test_vector_performance()
        
        # Test 3: Semantic Search Accuracy
        print("🎯 Testing semantic search accuracy...")
        results['semantic_accuracy'] = self._test_semantic_search()
        
        # Test 4: Memory Consolidation
        print("🔄 Testing memory consolidation...")
        results['consolidation'] = self._test_consolidation()
        
        # Test 5: Feedback Learning
        print("🐾 Testing cat paw feedback learning...")
        results['feedback_learning'] = self._test_feedback_learning()
        
        # Test 6: Scale Performance
        print("📈 Testing scale performance...")
        results['scale_performance'] = self._test_scale_performance()
        
        # Test 7: Cross-Session Memory
        print("💾 Testing cross-session memory...")
        results['cross_session'] = self._test_cross_session_memory()
        
        # Generate report
        self._generate_benchmark_report(results)
        
        return results
    
    def _test_basic_operations(self) -> Dict:
        """Test basic memory operations"""
        try:
            memory_manager = EnhancedMemoryManager()
            
            # Test memory entry addition
            start_time = time.time()
            for i in range(100):
                entry = {
                    'content': f'Test entry {i}',
                    'type': 'test',
                    'importance': random.uniform(0.1, 0.9)
                }
                memory_manager.add_memory_entry_enhanced(entry)
            
            add_time = time.time() - start_time
            
            # Test memory retrieval
            start_time = time.time()
            stats = memory_manager.get_comprehensive_stats()
            retrieval_time = time.time() - start_time
            
            # Test memory search
            start_time = time.time()
            context = memory_manager.get_feedback_context("test query", "general")
            search_time = time.time() - start_time
            
            memory_manager.shutdown()
            
            return {
                'add_performance': {
                    'total_time': add_time,
                    'avg_time_per_entry': add_time / 100,
                    'entries_per_second': 100 / add_time
                },
                'retrieval_performance': {
                    'time': retrieval_time,
                    'memory_entries': stats['basic_stats']['memory_entries']
                },
                'search_performance': {
                    'time': search_time,
                    'context_found': len(context) > 0
                }
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _test_vector_performance(self) -> Dict:
        """Test vector memory performance"""
        try:
            vector_memory = EnhancedVectorMemory()
            
            # Test vector addition
            start_time = time.time()
            vector_ids = []
            for i, (question, answer) in enumerate(self.test_data[:50]):
                vector_id = vector_memory.add_vector(
                    text=f"{question} {answer}",
                    category='test',
                    importance=random.uniform(0.3, 0.9)
                )
                vector_ids.append(vector_id)
            
            add_time = time.time() - start_time
            
            # Test vector search
            start_time = time.time()
            search_results = []
            for query in ["Python function", "machine learning", "error handling"]:
                results = vector_memory.search_similar(query_text=query, top_k=5)
                search_results.extend(results)
            
            search_time = time.time() - start_time
            
            # Test hybrid search
            start_time = time.time()
            hybrid_results = vector_memory.search_hybrid("code debugging tips", top_k=10)
            hybrid_time = time.time() - start_time
            
            vector_memory.close()
            
            return {
                'vector_addition': {
                    'total_time': add_time,
                    'vectors_added': len(vector_ids),
                    'avg_time_per_vector': add_time / len(vector_ids)
                },
                'semantic_search': {
                    'total_time': search_time,
                    'queries_tested': 3,
                    'avg_time_per_query': search_time / 3,
                    'total_results': len(search_results)
                },
                'hybrid_search': {
                    'time': hybrid_time,
                    'results_found': len(hybrid_results)
                },
                'embeddings_enabled': vector_memory.embeddings_enabled
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _test_semantic_search(self) -> Dict:
        """Test semantic search accuracy"""
        try:
            vector_memory = EnhancedVectorMemory()
            memory_manager = EnhancedMemoryManager()
            
            # Add test data with known relationships
            test_queries = [
                ("Python programming", ["function", "code", "programming"]),
                ("machine learning concepts", ["neural", "learning", "algorithm"]),
                ("debugging problems", ["error", "debug", "fix"]),
                ("user preferences", ["prefer", "like", "choose"])
            ]
            
            # Add diverse test content
            for question, answer in self.test_data:
                vector_memory.add_vector(
                    text=f"{question} {answer}",
                    category='test_accuracy'
                )
            
            accuracy_scores = []
            
            for query, expected_terms in test_queries:
                results = vector_memory.search_similar(query_text=query, top_k=5)
                
                # Calculate relevance score
                relevance_score = 0
                for result in results:
                    text = result.get('text', '').lower()
                    term_matches = sum(1 for term in expected_terms if term in text)
                    relevance_score += (term_matches / len(expected_terms)) * result.get('similarity', 0)
                
                if results:
                    avg_relevance = relevance_score / len(results)
                    accuracy_scores.append(avg_relevance)
            
            vector_memory.close()
            memory_manager.shutdown()
            
            return {
                'queries_tested': len(test_queries),
                'accuracy_scores': accuracy_scores,
                'average_accuracy': sum(accuracy_scores) / len(accuracy_scores) if accuracy_scores else 0,
                'accuracy_rating': self._rate_accuracy(sum(accuracy_scores) / len(accuracy_scores) if accuracy_scores else 0)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _test_consolidation(self) -> Dict:
        """Test memory consolidation"""
        try:
            memory_manager = EnhancedMemoryManager()
            
            # Simulate a session
            session_entries = []
            session_id = "test_session_001"
            
            memory_manager.start_session(session_id)
            
            # Add varied session content
            topics = ['python', 'debugging', 'functions', 'errors']
            for i, topic in enumerate(topics):
                entry = {
                    'type': 'user_input',
                    'text': f'Tell me about {topic} in programming',
                    'timestamp': time.time() + i,
                    'topic': topic
                }
                session_entries.append(entry)
                memory_manager.session_entries.append(entry)
            
            # Test consolidation
            start_time = time.time()
            if memory_manager.consolidator:
                consolidation = memory_manager.consolidator.consolidate_session(session_entries, session_id)
            else:
                consolidation = {'status': 'consolidator_not_available'}
            
            consolidation_time = time.time() - start_time
            
            memory_manager.end_session()
            memory_manager.shutdown()
            
            return {
                'consolidation_time': consolidation_time,
                'session_entries': len(session_entries),
                'consolidation_created': consolidation is not None,
                'consolidation_data': consolidation if isinstance(consolidation, dict) else {}
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _test_feedback_learning(self) -> Dict:
        """Test cat paw feedback learning"""
        try:
            memory_manager = EnhancedMemoryManager()
            
            feedback_tests = [
                ("How do I debug Python code?", "Use print statements and debugger", "yes"),
                ("What is machine learning?", "Complex mathematical algorithms", "no"),
                ("Explain functions in Python", "Reusable code blocks with def", "yes"),
                ("How to handle errors?", "Ignore them and continue", "no")
            ]
            
            learning_results = []
            
            for i, (query, response, feedback) in enumerate(feedback_tests):
                message_id = f"test_msg_{i}"
                
                # Process feedback
                start_time = time.time()
                insights = memory_manager.process_feedback_enhanced(
                    message_id=message_id,
                    feedback=feedback,
                    message_content=response,
                    user_query=query
                )
                feedback_time = time.time() - start_time
                
                learning_results.append({
                    'query': query,
                    'feedback': feedback,
                    'processing_time': feedback_time,
                    'insights_generated': len(insights) > 0 if insights else False
                })
            
            # Test feedback context generation
            context = memory_manager.get_feedback_context("debug python", "code")
            
            memory_manager.shutdown()
            
            return {
                'feedback_tests': len(feedback_tests),
                'learning_results': learning_results,
                'avg_processing_time': sum(r['processing_time'] for r in learning_results) / len(learning_results),
                'context_generated': len(context) > 0,
                'feedback_stats': memory_manager.get_feedback_stats()
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _test_scale_performance(self) -> Dict:
        """Test performance at scale"""
        try:
            vector_memory = EnhancedVectorMemory()
            
            # Test with increasing data sizes
            scale_results = []
            
            for scale in [100, 500, 1000, 2000]:
                # Add vectors
                start_time = time.time()
                for i in range(scale):
                    vector_memory.add_vector(
                        text=f"Scaled test entry {i} with content about topic {i % 10}",
                        category=f'scale_test_{scale}',
                        importance=random.uniform(0.1, 0.9)
                    )
                add_time = time.time() - start_time
                
                # Test search performance
                start_time = time.time()
                results = vector_memory.search_similar(query_text="test content topic", top_k=10)
                search_time = time.time() - start_time
                
                scale_results.append({
                    'scale': scale,
                    'add_time': add_time,
                    'search_time': search_time,
                    'results_found': len(results),
                    'add_rate': scale / add_time,
                    'search_efficiency': len(results) / search_time if search_time > 0 else 0
                })
            
            vector_memory.close()
            
            return {
                'scale_tests': scale_results,
                'performance_degradation': self._analyze_performance_degradation(scale_results),
                'scalability_rating': self._rate_scalability(scale_results)
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _test_cross_session_memory(self) -> Dict:
        """Test memory persistence across sessions"""
        try:
            # Session 1
            memory_manager1 = EnhancedMemoryManager()
            session1_id = "cross_session_test_1"
            
            memory_manager1.start_session(session1_id)
            
            # Add content in session 1
            test_content = [
                "I prefer Python for data science",
                "My favorite IDE is VSCode", 
                "I work on machine learning projects"
            ]
            
            for content in test_content:
                entry = {
                    'content': content,
                    'type': 'user_preference',
                    'session_id': session1_id
                }
                memory_manager1.add_memory_entry_enhanced(entry)
            
            memory_manager1.end_session()
            memory_manager1.shutdown()
            
            # Small delay to simulate time passage
            time.sleep(0.1)
            
            # Session 2 - New instance
            memory_manager2 = EnhancedMemoryManager()
            session2_id = "cross_session_test_2"
            
            memory_manager2.start_session(session2_id)
            
            # Test if previous session data is accessible
            context = memory_manager2.get_feedback_context("Python programming", "code")
            stats = memory_manager2.get_comprehensive_stats()
            
            # Add new content in session 2
            memory_manager2.add_memory_entry_enhanced({
                'content': 'Learning about neural networks',
                'type': 'learning',
                'session_id': session2_id
            })
            
            memory_manager2.end_session()
            memory_manager2.shutdown()
            
            return {
                'session1_entries': len(test_content),
                'session2_context_found': len(context) > 0,
                'memory_persistence': stats['basic_stats']['memory_entries'] > 0,
                'cross_session_success': len(context) > 0 and stats['basic_stats']['memory_entries'] > 0
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _rate_accuracy(self, score: float) -> str:
        """Rate accuracy score"""
        if score >= 0.9:
            return "Excellent"
        elif score >= 0.8:
            return "Very Good"
        elif score >= 0.7:
            return "Good"
        elif score >= 0.6:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def _analyze_performance_degradation(self, scale_results: List[Dict]) -> Dict:
        """Analyze performance degradation with scale"""
        if len(scale_results) < 2:
            return {'degradation': 'insufficient_data'}
        
        # Calculate degradation rates
        add_rates = [r['add_rate'] for r in scale_results]
        search_times = [r['search_time'] for r in scale_results]
        
        add_degradation = (add_rates[0] - add_rates[-1]) / add_rates[0] if add_rates[0] > 0 else 0
        search_degradation = (search_times[-1] - search_times[0]) / search_times[0] if search_times[0] > 0 else 0
        
        return {
            'add_rate_degradation': add_degradation,
            'search_time_increase': search_degradation,
            'overall_degradation': (add_degradation + search_degradation) / 2
        }
    
    def _rate_scalability(self, scale_results: List[Dict]) -> str:
        """Rate scalability performance"""
        degradation = self._analyze_performance_degradation(scale_results)
        overall_deg = degradation.get('overall_degradation', 1.0)
        
        if overall_deg < 0.2:
            return "Excellent Scalability"
        elif overall_deg < 0.4:
            return "Good Scalability"
        elif overall_deg < 0.6:
            return "Fair Scalability"
        else:
            return "Poor Scalability"
    
    def _generate_benchmark_report(self, results: Dict):
        """Generate comprehensive benchmark report"""
        print("\n🎯 BENCHMARK RESULTS")
        print("=" * 50)
        
        # Basic Operations
        if 'basic_operations' in results:
            basic = results['basic_operations']
            if 'error' not in basic:
                print(f"📝 Basic Operations:")
                print(f"   Entries/sec: {basic['add_performance']['entries_per_second']:.1f}")
                print(f"   Retrieval time: {basic['retrieval_performance']['time']*1000:.1f}ms")
                print(f"   Search time: {basic['search_performance']['time']*1000:.1f}ms")
        
        # Vector Performance
        if 'vector_performance' in results:
            vector = results['vector_performance']
            if 'error' not in vector:
                print(f"\n🔍 Vector Performance:")
                print(f"   Embeddings enabled: {vector['embeddings_enabled']}")
                print(f"   Vector add time: {vector['vector_addition']['avg_time_per_vector']*1000:.1f}ms")
                print(f"   Search time: {vector['semantic_search']['avg_time_per_query']*1000:.1f}ms")
        
        # Semantic Accuracy
        if 'semantic_accuracy' in results:
            accuracy = results['semantic_accuracy']
            if 'error' not in accuracy:
                print(f"\n🎯 Semantic Search Accuracy:")
                print(f"   Average accuracy: {accuracy['average_accuracy']:.2f}")
                print(f"   Rating: {accuracy['accuracy_rating']}")
        
        # Feedback Learning
        if 'feedback_learning' in results:
            feedback = results['feedback_learning']
            if 'error' not in feedback:
                print(f"\n🐾 Feedback Learning:")
                print(f"   Processing time: {feedback['avg_processing_time']*1000:.1f}ms")
                print(f"   Context generated: {feedback['context_generated']}")
        
        # Scale Performance
        if 'scale_performance' in results:
            scale = results['scale_performance']
            if 'error' not in scale:
                print(f"\n📈 Scale Performance:")
                print(f"   Scalability rating: {scale['scalability_rating']}")
                print(f"   Performance degradation: {scale['performance_degradation']['overall_degradation']:.2f}")
        
        # Cross-Session Memory
        if 'cross_session' in results:
            cross = results['cross_session']
            if 'error' not in cross:
                print(f"\n💾 Cross-Session Memory:")
                print(f"   Persistence: {cross['cross_session_success']}")
                print(f"   Memory entries retained: {cross['memory_persistence']}")
        
        # Overall Assessment
        print(f"\n✅ OVERALL ASSESSMENT")
        print("=" * 30)
        
        success_rate = self._calculate_overall_success_rate(results)
        print(f"Success Rate: {success_rate:.1%}")
        
        if success_rate >= 0.9:
            print("🏆 EXCELLENT - Memory system exceeds expectations")
        elif success_rate >= 0.8:
            print("🥈 VERY GOOD - Memory system performs well")
        elif success_rate >= 0.7:
            print("🥉 GOOD - Memory system meets requirements")
        else:
            print("⚠️  NEEDS IMPROVEMENT - Some components need optimization")
        
        # Save detailed results
        self._save_benchmark_results(results)
    
    def _calculate_overall_success_rate(self, results: Dict) -> float:
        """Calculate overall success rate"""
        success_factors = []
        
        # Basic operations success
        if 'basic_operations' in results and 'error' not in results['basic_operations']:
            success_factors.append(1.0)
        else:
            success_factors.append(0.0)
        
        # Vector performance success
        if 'vector_performance' in results and 'error' not in results['vector_performance']:
            vector = results['vector_performance']
            if vector.get('embeddings_enabled', False):
                success_factors.append(1.0)
            else:
                success_factors.append(0.7)  # Fallback mode still works
        else:
            success_factors.append(0.0)
        
        # Semantic accuracy success
        if 'semantic_accuracy' in results and 'error' not in results['semantic_accuracy']:
            accuracy = results['semantic_accuracy'].get('average_accuracy', 0)
            success_factors.append(min(accuracy / 0.8, 1.0))  # Target 80% accuracy
        else:
            success_factors.append(0.0)
        
        # Cross-session success
        if 'cross_session' in results and 'error' not in results['cross_session']:
            if results['cross_session'].get('cross_session_success', False):
                success_factors.append(1.0)
            else:
                success_factors.append(0.5)
        else:
            success_factors.append(0.0)
        
        return sum(success_factors) / len(success_factors) if success_factors else 0.0
    
    def _save_benchmark_results(self, results: Dict):
        """Save detailed benchmark results"""
        try:
            timestamp = int(time.time())
            results_file = Path(__file__).parent / f"benchmark_results_{timestamp}.json"
            
            benchmark_data = {
                'timestamp': timestamp,
                'version': '2.0',
                'system_info': self._get_system_info(),
                'results': results
            }
            
            with open(results_file, 'w') as f:
                json.dump(benchmark_data, f, indent=2)
            
            print(f"\n📊 Detailed results saved to: {results_file}")
            
        except Exception as e:
            print(f"Warning: Could not save results: {e}")
    
    def _get_system_info(self) -> Dict:
        """Get system information"""
        try:
            import platform
            import psutil
            
            return {
                'platform': platform.platform(),
                'python_version': platform.python_version(),
                'cpu_count': psutil.cpu_count(),
                'memory_gb': round(psutil.virtual_memory().total / (1024**3), 1),
                'disk_free_gb': round(psutil.disk_usage('.').free / (1024**3), 1)
            }
        except Exception:
            return {'system_info': 'unavailable'}

def main():
    """Run memory benchmark"""
    benchmark = MemoryBenchmark()
    results = benchmark.run_full_benchmark()
    return results

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Benchmark interrupted by user")
    except Exception as e:
        print(f"❌ Benchmark failed: {e}")
        import traceback
        traceback.print_exc()
