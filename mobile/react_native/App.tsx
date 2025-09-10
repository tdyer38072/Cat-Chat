import React, { useEffect } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { QueryClient, QueryClientProvider } from 'react-query';
import { View, StatusBar, Platform } from 'react-native';

// Screens
import ChatScreen from './src/screens/ChatScreen';
import MemoryScreen from './src/screens/MemoryScreen';
import CodeScreen from './src/screens/CodeScreen';
import SettingsScreen from './src/screens/SettingsScreen';
import FirelanesScreen from './src/screens/FirelanesScreen';

// Services
import MobileNotificationService from './src/services/NotificationService';
import { ApiService } from './src/services/ApiService';
import { OfflineService } from './src/services/OfflineService';

// Store
import { useAppStore } from './src/store/AppStore';

// Hooks
import { useNetworkStatus } from './src/hooks/useNetworkStatus';
import { useTheme } from './src/hooks/useTheme';

const Tab = createBottomTabNavigator();
const queryClient = new QueryClient();

function TabNavigator() {
  const { theme } = useTheme();
  const { isConnected } = useNetworkStatus();
  
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        tabBarIcon: ({ focused, color, size }) => {
          let iconName: string;

          switch (route.name) {
            case 'Chat':
              iconName = 'chat';
              break;
            case 'Memory':
              iconName = 'history';
              break;
            case 'Code':
              iconName = 'code';
              break;
            case 'Firelanes':
              iconName = 'auto-awesome';
              break;
            case 'Settings':
              iconName = 'settings';
              break;
            default:
              iconName = 'circle';
          }

          return <Icon name={iconName} size={size} color={color} />;
        },
        tabBarActiveTintColor: theme.colors.primary,
        tabBarInactiveTintColor: theme.colors.text.secondary,
        tabBarStyle: {
          backgroundColor: theme.colors.background.secondary,
          borderTopColor: theme.colors.border,
          elevation: 8,
          shadowOffset: { width: 0, height: -2 },
          shadowOpacity: 0.1,
          shadowRadius: 4,
        },
        headerStyle: {
          backgroundColor: theme.colors.background.primary,
          borderBottomColor: theme.colors.border,
        },
        headerTintColor: theme.colors.text.primary,
        headerTitleStyle: {
          fontWeight: '600',
        },
      })}
    >
      <Tab.Screen 
        name="Chat" 
        component={ChatScreen}
        options={{
          title: 'CAT CHAT',
          tabBarBadge: isConnected ? undefined : '!',
        }}
      />
      <Tab.Screen 
        name="Memory" 
        component={MemoryScreen}
        options={{ title: 'Memory' }}
      />
      <Tab.Screen 
        name="Code" 
        component={CodeScreen}
        options={{ title: 'Code' }}
      />
      <Tab.Screen 
        name="Firelanes" 
        component={FirelanesScreen}
        options={{ title: 'Automation' }}
      />
      <Tab.Screen 
        name="Settings" 
        component={SettingsScreen}
        options={{ title: 'Settings' }}
      />
    </Tab.Navigator>
  );
}

function App(): JSX.Element {
  const { initializeApp, theme } = useAppStore();
  const { isConnected } = useNetworkStatus();

  useEffect(() => {
    // Initialize app services
    const initServices = async () => {
      try {
        // Initialize API service
        const apiService = new ApiService();
        
        // Initialize offline service
        const offlineService = new OfflineService();
        
        // Initialize notification service
        const notificationService = new MobileNotificationService(apiService);
        
        // Initialize app store
        await initializeApp({
          apiService,
          offlineService,
          notificationService,
        });
        
        // Start offline sync if connected
        if (isConnected) {
          await offlineService.syncWhenOnline();
        }
        
        console.log('✅ CAT CHAT Mobile initialized successfully');
      } catch (error) {
        console.error('❌ Failed to initialize CAT CHAT Mobile:', error);
      }
    };

    initServices();
  }, [initializeApp]);

  // Auto-sync when connection is restored
  useEffect(() => {
    if (isConnected) {
      const offlineService = useAppStore.getState().offlineService;
      if (offlineService) {
        offlineService.syncWhenOnline();
      }
    }
  }, [isConnected]);

  return (
    <SafeAreaProvider>
      <QueryClientProvider client={queryClient}>
        <NavigationContainer>
          <StatusBar
            barStyle={theme.statusBar.style}
            backgroundColor={theme.statusBar.backgroundColor}
            translucent={Platform.OS === 'android'}
          />
          <View style={{ 
            flex: 1, 
            backgroundColor: theme.colors.background.primary 
          }}>
            <TabNavigator />
          </View>
        </NavigationContainer>
      </QueryClientProvider>
    </SafeAreaProvider>
  );
}

export default App;
