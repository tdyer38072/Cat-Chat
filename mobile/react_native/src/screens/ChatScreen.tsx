import React, { useState, useEffect, useRef } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  ScrollView,
  StyleSheet,
  Alert,
  Keyboard,
  Platform,
  StatusBar,
  Dimensions,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { SafeAreaView } from 'react-native-safe-area-context';

// Hooks
import { useChat } from '../hooks/useChat';
import { useVoice } from '../hooks/useVoice';
import { useTheme } from '../hooks/useTheme';
import { useNetworkStatus } from '../hooks/useNetworkStatus';

// Components
import ChatBubble from '../components/ChatBubble';
import VoiceButton from '../components/VoiceButton';
import TypingIndicator from '../components/TypingIndicator';
import ConnectionBanner from '../components/ConnectionBanner';

// Store
import { useAppStore } from '../store/AppStore';

const { height: screenHeight } = Dimensions.get('window');

interface Message {
  id: string;
  text: string;
  isUser: boolean;
  timestamp: Date;
  persona?: string;
  status?: 'sending' | 'sent' | 'error';
}

const ChatScreen: React.FC = () => {
  const { theme } = useTheme();
  const { isConnected } = useNetworkStatus();
  const { 
    messages, 
    isTyping, 
    sendMessage, 
    currentPersona,
    setPersona 
  } = useChat();
  const { 
    isRecording, 
    isProcessing, 
    startRecording, 
    stopRecording,
    audioLevel 
  } = useVoice();

  const [inputText, setInputText] = useState('');
  const [keyboardHeight, setKeyboardHeight] = useState(0);
  const scrollViewRef = useRef<ScrollView>(null);
  
  // Get app services from store
  const { apiService, offlineService } = useAppStore();

  useEffect(() => {
    const keyboardDidShowListener = Keyboard.addListener(
      Platform.OS === 'ios' ? 'keyboardWillShow' : 'keyboardDidShow',
      (e) => setKeyboardHeight(e.endCoordinates.height)
    );
    const keyboardDidHideListener = Keyboard.addListener(
      Platform.OS === 'ios' ? 'keyboardWillHide' : 'keyboardDidHide',
      () => setKeyboardHeight(0)
    );

    return () => {
      keyboardDidShowListener.remove();
      keyboardDidHideListener.remove();
    };
  }, []);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (scrollViewRef.current) {
      scrollViewRef.current.scrollToEnd({ animated: true });
    }
  }, [messages]);

  const handleSendMessage = async () => {
    if (!inputText.trim()) return;

    const messageText = inputText.trim();
    setInputText('');
    Keyboard.dismiss();

    try {
      await sendMessage(messageText);
    } catch (error) {
      console.error('Failed to send message:', error);
      Alert.alert(
        'Send Failed',
        isConnected 
          ? 'Failed to send message. Please try again.'
          : 'Message saved offline and will sync when connection is restored.',
        [{ text: 'OK' }]
      );
    }
  };

  const handleVoicePress = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const handlePersonaChange = () => {
    // Show persona selector modal or dropdown
    Alert.alert(
      'Select AI Persona',
      'Choose your AI assistant personality',
      [
        { text: 'CAT CHAT', onPress: () => setPersona('daemon_girl') },
        { text: 'Tech Assistant', onPress: () => setPersona('technical_assistant') },
        { text: 'Creative Writer', onPress: () => setPersona('creative_writer') },
        { text: 'Cancel', style: 'cancel' },
      ]
    );
  };

  const getPersonaName = (personaId: string) => {
    const personas = {
      'daemon_girl': 'CAT CHAT',
      'technical_assistant': 'Tech Assistant',
      'creative_writer': 'Creative Writer',
    };
    return personas[personaId as keyof typeof personas] || 'CAT CHAT';
  };

  const styles = createStyles(theme, keyboardHeight);

  return (
    <SafeAreaView style={styles.container}>
      <StatusBar
        barStyle={theme.statusBar.style}
        backgroundColor={theme.statusBar.backgroundColor}
      />
      
      {/* Connection Banner */}
      {!isConnected && <ConnectionBanner />}
      
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity 
          style={styles.personaButton}
          onPress={handlePersonaChange}
        >
          <Icon name="face" size={24} color={theme.colors.primary} />
          <Text style={styles.personaText}>
            {getPersonaName(currentPersona)}
          </Text>
          <Icon name="keyboard-arrow-down" size={20} color={theme.colors.text.secondary} />
        </TouchableOpacity>
        
        <View style={styles.statusIndicator}>
          <View style={[
            styles.statusDot, 
            { backgroundColor: isConnected ? '#4CAF50' : '#FF9800' }
          ]} />
          <Text style={styles.statusText}>
            {isConnected ? 'Online' : 'Offline'}
          </Text>
        </View>
      </View>

      {/* Messages */}
      <ScrollView
        ref={scrollViewRef}
        style={styles.messagesContainer}
        contentContainerStyle={styles.messagesContent}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        {messages.map((message: Message) => (
          <ChatBubble
            key={message.id}
            message={message}
            theme={theme}
          />
        ))}
        
        {isTyping && (
          <TypingIndicator 
            persona={currentPersona}
            theme={theme}
          />
        )}
      </ScrollView>

      {/* Input Area */}
      <View style={[styles.inputContainer, { marginBottom: keyboardHeight }]}>
        <View style={styles.inputRow}>
          <TextInput
            style={styles.textInput}
            placeholder="Type your message..."
            placeholderTextColor={theme.colors.text.secondary}
            value={inputText}
            onChangeText={setInputText}
            multiline
            maxLength={2000}
            onSubmitEditing={handleSendMessage}
            blurOnSubmit={false}
          />
          
          <VoiceButton
            isRecording={isRecording}
            isProcessing={isProcessing}
            audioLevel={audioLevel}
            onPress={handleVoicePress}
            theme={theme}
            style={styles.voiceButton}
          />
          
          <TouchableOpacity
            style={[
              styles.sendButton,
              { 
                backgroundColor: inputText.trim() 
                  ? theme.colors.primary 
                  : theme.colors.disabled 
              }
            ]}
            onPress={handleSendMessage}
            disabled={!inputText.trim() || isTyping}
          >
            <Icon 
              name="send" 
              size={20} 
              color={inputText.trim() ? '#FFFFFF' : theme.colors.text.disabled} 
            />
          </TouchableOpacity>
        </View>
        
        {/* Voice Recording Status */}
        {isRecording && (
          <View style={styles.recordingStatus}>
            <View style={styles.recordingIndicator}>
              <View style={styles.recordingDot} />
              <Text style={styles.recordingText}>Recording...</Text>
            </View>
            <Text style={styles.recordingTip}>Tap voice button to stop</Text>
          </View>
        )}
        
        {/* Processing Status */}
        {isProcessing && (
          <View style={styles.processingStatus}>
            <Icon name="settings" size={16} color={theme.colors.primary} />
            <Text style={styles.processingText}>Processing voice...</Text>
          </View>
        )}
      </View>
    </SafeAreaView>
  );
};

const createStyles = (theme: any, keyboardHeight: number) => StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: theme.colors.background.primary,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: theme.colors.border,
    backgroundColor: theme.colors.background.secondary,
  },
  personaButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 12,
    paddingVertical: 8,
    backgroundColor: theme.colors.background.primary,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: theme.colors.border,
  },
  personaText: {
    fontSize: 14,
    fontWeight: '600',
    color: theme.colors.text.primary,
    marginHorizontal: 8,
  },
  statusIndicator: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  statusDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginRight: 6,
  },
  statusText: {
    fontSize: 12,
    color: theme.colors.text.secondary,
    fontWeight: '500',
  },
  messagesContainer: {
    flex: 1,
  },
  messagesContent: {
    paddingHorizontal: 16,
    paddingVertical: 8,
  },
  inputContainer: {
    padding: 16,
    backgroundColor: theme.colors.background.secondary,
    borderTopWidth: 1,
    borderTopColor: theme.colors.border,
  },
  inputRow: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    gap: 8,
  },
  textInput: {
    flex: 1,
    borderWidth: 1,
    borderColor: theme.colors.border,
    borderRadius: 20,
    paddingHorizontal: 16,
    paddingVertical: 12,
    maxHeight: 100,
    fontSize: 16,
    color: theme.colors.text.primary,
    backgroundColor: theme.colors.background.primary,
  },
  voiceButton: {
    // Styles handled by VoiceButton component
  },
  sendButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
  },
  recordingStatus: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginTop: 8,
    paddingHorizontal: 16,
  },
  recordingIndicator: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  recordingDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#FF5252',
    marginRight: 8,
  },
  recordingText: {
    fontSize: 14,
    color: '#FF5252',
    fontWeight: '500',
  },
  recordingTip: {
    fontSize: 12,
    color: theme.colors.text.secondary,
    fontStyle: 'italic',
  },
  processingStatus: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 8,
    paddingHorizontal: 16,
  },
  processingText: {
    fontSize: 14,
    color: theme.colors.primary,
    marginLeft: 8,
    fontWeight: '500',
  },
});

export default ChatScreen;
