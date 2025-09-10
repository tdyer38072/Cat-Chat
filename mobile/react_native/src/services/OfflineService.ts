import AsyncStorage from '@react-native-async-storage/async-storage';
import SQLite from 'react-native-sqlite-storage';
import NetInfo from '@react-native-netinfo/netinfo';
import { ApiService } from './ApiService';

SQLite.DEBUG(false);
SQLite.enablePromise(true);

export interface OfflineAction {
  id: string;
  actionType: string;
  data: any;
  timestamp: number;
  userId: string;
  status: 'pending' | 'syncing' | 'completed' | 'failed';
  retryCount: number;
  errorMessage?: string;
}

export interface LocalConversation {
  id: string;
  userMessage: string;
  aiResponse: string;
  personaId: string;
  timestamp: number;
  userId: string;
  synced: boolean;
}

export interface SyncStats {
  startedAt: string;
  completedAt?: string;
  actionsProcessed: number;
  actionsSuccessful: number;
  actionsFailed: number;
  conversationsSynced: number;
  errors: string[];
}

export class OfflineService {
  private db: SQLite.SQLiteDatabase | null = null;
  private isOnline: boolean = true;
  private isSyncing: boolean = false;
  private apiService: ApiService | null = null;
  private userId: string = 'mobile_user';

  // Event callbacks
  public onSyncProgress?: (current: number, total: number, message: string) => void;
  public onSyncComplete?: (stats: SyncStats) => void;
  public onSyncError?: (error: string) => void;

  constructor(userId: string = 'mobile_user') {
    this.userId = userId;
    this.init();
    this.monitorNetworkStatus();
  }

  private async init() {
    try {
      await this.initDatabase();
      console.log('✅ Offline service initialized');
    } catch (error) {
      console.error('❌ Failed to initialize offline service:', error);
    }
  }

  private async initDatabase(): Promise<void> {
    try {
      this.db = await SQLite.openDatabase({
        name: 'catchat_offline.db',
        location: 'default',
        createFromLocation: '~www/catchat_offline.db',
      });

      // Create tables
      await this.db.executeSql(`
        CREATE TABLE IF NOT EXISTS offline_actions (
          id TEXT PRIMARY KEY,
          action_type TEXT NOT NULL,
          data TEXT NOT NULL,
          timestamp REAL NOT NULL,
          user_id TEXT NOT NULL,
          status TEXT DEFAULT 'pending',
          retry_count INTEGER DEFAULT 0,
          error_message TEXT,
          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
      `);

      await this.db.executeSql(`
        CREATE TABLE IF NOT EXISTS local_conversations (
          id TEXT PRIMARY KEY,
          user_message TEXT NOT NULL,
          ai_response TEXT NOT NULL,
          persona_id TEXT NOT NULL,
          timestamp REAL NOT NULL,
          user_id TEXT NOT NULL,
          synced BOOLEAN DEFAULT FALSE,
          created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
      `);

      await this.db.executeSql(`
        CREATE TABLE IF NOT EXISTS sync_metadata (
          key TEXT PRIMARY KEY,
          value TEXT NOT NULL,
          updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
      `);

      console.log('✅ Offline database initialized');
    } catch (error) {
      console.error('❌ Database initialization failed:', error);
      throw error;
    }
  }

  private monitorNetworkStatus() {
    NetInfo.addEventListener((state) => {
      const wasOnline = this.isOnline;
      this.isOnline = state.isConnected ?? false;
      
      console.log(`🌐 Network status changed: ${this.isOnline ? 'Online' : 'Offline'}`);
      
      // Auto-sync when connection is restored
      if (!wasOnline && this.isOnline && this.apiService) {
        this.syncWhenOnline();
      }
    });
  }

  setApiService(apiService: ApiService) {
    this.apiService = apiService;
  }

  // Queue offline action
  async queueOfflineAction(actionType: string, data: any): Promise<string> {
    try {
      if (!this.db) throw new Error('Database not initialized');

      const actionId = `${actionType}_${Date.now()}_${this.userId}`;
      const action: OfflineAction = {
        id: actionId,
        actionType,
        data,
        timestamp: Date.now(),
        userId: this.userId,
        status: 'pending',
        retryCount: 0,
      };

      await this.db.executeSql(
        `INSERT INTO offline_actions 
         (id, action_type, data, timestamp, user_id, status, retry_count)
         VALUES (?, ?, ?, ?, ?, ?, ?)`,
        [
          action.id,
          action.actionType,
          JSON.stringify(action.data),
          action.timestamp,
          action.userId,
          action.status,
          action.retryCount,
        ]
      );

      console.log(`✅ Queued offline action: ${actionType} (ID: ${actionId})`);
      return actionId;
    } catch (error) {
      console.error('❌ Failed to queue offline action:', error);
      return '';
    }
  }

  // Store conversation locally
  async storeConversationLocally(
    userMessage: string,
    aiResponse: string,
    personaId: string
  ): Promise<string> {
    try {
      if (!this.db) throw new Error('Database not initialized');

      const conversationId = `local_conv_${Date.now()}_${this.userId}`;
      const conversation: LocalConversation = {
        id: conversationId,
        userMessage,
        aiResponse,
        personaId,
        timestamp: Date.now(),
        userId: this.userId,
        synced: false,
      };

      await this.db.executeSql(
        `INSERT INTO local_conversations 
         (id, user_message, ai_response, persona_id, timestamp, user_id, synced)
         VALUES (?, ?, ?, ?, ?, ?, ?)`,
        [
          conversation.id,
          conversation.userMessage,
          conversation.aiResponse,
          conversation.personaId,
          conversation.timestamp,
          conversation.userId,
          conversation.synced ? 1 : 0,
        ]
      );

      console.log(`✅ Stored conversation locally: ${conversationId}`);
      return conversationId;
    } catch (error) {
      console.error('❌ Failed to store conversation locally:', error);
      return '';
    }
  }

  // Get local conversations
  async getLocalConversations(limit: number = 50, includeSynced: boolean = true): Promise<LocalConversation[]> {
    try {
      if (!this.db) return [];

      const whereClause = includeSynced 
        ? 'WHERE user_id = ?' 
        : 'WHERE user_id = ? AND synced = 0';

      const [results] = await this.db.executeSql(
        `SELECT id, user_message, ai_response, persona_id, timestamp, synced
         FROM local_conversations 
         ${whereClause}
         ORDER BY timestamp DESC 
         LIMIT ?`,
        [this.userId, limit]
      );

      const conversations: LocalConversation[] = [];
      for (let i = 0; i < results.rows.length; i++) {
        const row = results.rows.item(i);
        conversations.push({
          id: row.id,
          userMessage: row.user_message,
          aiResponse: row.ai_response,
          personaId: row.persona_id,
          timestamp: row.timestamp,
          userId: this.userId,
          synced: !!row.synced,
        });
      }

      return conversations;
    } catch (error) {
      console.error('❌ Failed to get local conversations:', error);
      return [];
    }
  }

  // Get pending actions
  async getPendingActions(limit?: number): Promise<OfflineAction[]> {
    try {
      if (!this.db) return [];

      const limitClause = limit ? `LIMIT ${limit}` : '';
      const [results] = await this.db.executeSql(
        `SELECT id, action_type, data, timestamp, user_id, status, retry_count, error_message
         FROM offline_actions 
         WHERE user_id = ? AND status IN ('pending', 'failed')
         ORDER BY timestamp ASC
         ${limitClause}`,
        [this.userId]
      );

      const actions: OfflineAction[] = [];
      for (let i = 0; i < results.rows.length; i++) {
        const row = results.rows.item(i);
        actions.push({
          id: row.id,
          actionType: row.action_type,
          data: JSON.parse(row.data),
          timestamp: row.timestamp,
          userId: row.user_id,
          status: row.status,
          retryCount: row.retry_count,
          errorMessage: row.error_message,
        });
      }

      return actions;
    } catch (error) {
      console.error('❌ Failed to get pending actions:', error);
      return [];
    }
  }

  // Update action status
  async updateActionStatus(
    actionId: string,
    status: OfflineAction['status'],
    errorMessage?: string,
    incrementRetry: boolean = false
  ): Promise<void> {
    try {
      if (!this.db) return;

      if (incrementRetry) {
        await this.db.executeSql(
          `UPDATE offline_actions 
           SET status = ?, error_message = ?, retry_count = retry_count + 1
           WHERE id = ?`,
          [status, errorMessage || null, actionId]
        );
      } else {
        await this.db.executeSql(
          `UPDATE offline_actions 
           SET status = ?, error_message = ?
           WHERE id = ?`,
          [status, errorMessage || null, actionId]
        );
      }
    } catch (error) {
      console.error('❌ Failed to update action status:', error);
    }
  }

  // Mark conversation as synced
  async markConversationSynced(conversationId: string): Promise<void> {
    try {
      if (!this.db) return;

      await this.db.executeSql(
        `UPDATE local_conversations SET synced = 1 WHERE id = ?`,
        [conversationId]
      );
    } catch (error) {
      console.error('❌ Failed to mark conversation as synced:', error);
    }
  }

  // Main sync function
  async syncWhenOnline(): Promise<SyncStats | null> {
    if (!this.isOnline || this.isSyncing || !this.apiService) {
      console.log('⏭️ Skipping sync: offline, already syncing, or no API service');
      return null;
    }

    this.isSyncing = true;

    try {
      const syncStats: SyncStats = {
        startedAt: new Date().toISOString(),
        actionsProcessed: 0,
        actionsSuccessful: 0,
        actionsFailed: 0,
        conversationsSynced: 0,
        errors: [],
      };

      console.log('🔄 Starting offline sync...');

      if (this.onSyncProgress) {
        this.onSyncProgress(0, 0, 'Starting sync...');
      }

      // Get pending actions
      const pendingActions = await this.getPendingActions(50); // Batch size
      const totalActions = pendingActions.length;

      console.log(`📋 Found ${totalActions} pending actions to sync`);

      // Process actions
      for (let i = 0; i < pendingActions.length; i++) {
        const action = pendingActions[i];

        try {
          if (this.onSyncProgress) {
            this.onSyncProgress(i + 1, totalActions, `Processing ${action.actionType}...`);
          }

          // Skip if too many retries
          if (action.retryCount >= 3) {
            await this.updateActionStatus(action.id, 'failed', 'Max retries exceeded');
            syncStats.actionsFailed++;
            continue;
          }

          // Update status to syncing
          await this.updateActionStatus(action.id, 'syncing');

          // Process based on action type
          const result = await this.processSyncAction(action);

          if (result.success) {
            await this.updateActionStatus(action.id, 'completed');
            syncStats.actionsSuccessful++;
          } else {
            const errorMsg = result.error || 'Unknown sync error';
            await this.updateActionStatus(action.id, 'failed', errorMsg, true);
            syncStats.actionsFailed++;
            syncStats.errors.push(`Action ${action.id}: ${errorMsg}`);
          }

          syncStats.actionsProcessed++;

          // Small delay to avoid overwhelming server
          await new Promise(resolve => setTimeout(resolve, 100));

        } catch (error) {
          const errorMsg = `Sync error: ${error}`;
          await this.updateActionStatus(action.id, 'failed', errorMsg, true);
          syncStats.actionsFailed++;
          syncStats.errors.push(`Action ${action.id}: ${errorMsg}`);
          console.error(`❌ Failed to sync action ${action.id}:`, error);
        }
      }

      // Sync local conversations
      await this.syncLocalConversations(syncStats);

      syncStats.completedAt = new Date().toISOString();

      console.log('✅ Sync completed:', syncStats);

      if (this.onSyncComplete) {
        this.onSyncComplete(syncStats);
      }

      return syncStats;

    } catch (error) {
      const errorMsg = `Sync failed: ${error}`;
      console.error('❌ Sync failed:', error);

      if (this.onSyncError) {
        this.onSyncError(errorMsg);
      }

      return null;
    } finally {
      this.isSyncing = false;
    }
  }

  private async processSyncAction(action: OfflineAction): Promise<{ success: boolean; error?: string }> {
    try {
      if (!this.apiService) {
        return { success: false, error: 'API service not available' };
      }

      switch (action.actionType) {
        case 'chat':
          const chatResult = await this.apiService.sendChatMessage(action.data);
          return { success: !!chatResult.success };

        case 'voice':
          const voiceResult = await this.apiService.sendVoiceConversation(action.data);
          return { success: !!voiceResult.success };

        case 'memory_search':
          const memoryResult = await this.apiService.searchMemory(action.data.query, action.data.limit);
          return { success: !!memoryResult };

        default:
          return { success: false, error: `Unknown action type: ${action.actionType}` };
      }
    } catch (error) {
      return { success: false, error: String(error) };
    }
  }

  private async syncLocalConversations(syncStats: SyncStats): Promise<void> {
    try {
      if (!this.apiService) return;

      const unsyncedConversations = await this.getLocalConversations(50, false);

      for (const conv of unsyncedConversations) {
        try {
          const result = await this.apiService.syncConversations({
            user_id: this.userId,
            conversations: [{
              user_message: conv.userMessage,
              ai_response: conv.aiResponse,
              persona_id: conv.personaId,
              timestamp: new Date(conv.timestamp).toISOString(),
            }],
          });

          if (result.success) {
            await this.markConversationSynced(conv.id);
            syncStats.conversationsSynced++;
          } else {
            const errorMsg = result.error || 'Failed to sync conversation';
            syncStats.errors.push(`Conversation ${conv.id}: ${errorMsg}`);
          }
        } catch (error) {
          const errorMsg = `Failed to sync conversation ${conv.id}: ${error}`;
          syncStats.errors.push(errorMsg);
          console.error('❌', errorMsg);
        }
      }
    } catch (error) {
      console.error('❌ Failed to sync local conversations:', error);
    }
  }

  // Get sync statistics
  async getSyncStatistics(): Promise<any> {
    try {
      if (!this.db) return { error: 'Database not initialized' };

      // Count actions by status
      const [actionResults] = await this.db.executeSql(
        `SELECT status, COUNT(*) as count 
         FROM offline_actions 
         WHERE user_id = ?
         GROUP BY status`,
        [this.userId]
      );

      const actionStats: { [key: string]: number } = {};
      for (let i = 0; i < actionResults.rows.length; i++) {
        const row = actionResults.rows.item(i);
        actionStats[row.status] = row.count;
      }

      // Count conversations
      const [convResults] = await this.db.executeSql(
        `SELECT 
           COUNT(*) as total,
           SUM(CASE WHEN synced = 1 THEN 1 ELSE 0 END) as synced,
           SUM(CASE WHEN synced = 0 THEN 1 ELSE 0 END) as unsynced
         FROM local_conversations 
         WHERE user_id = ?`,
        [this.userId]
      );

      const convRow = convResults.rows.item(0);
      const conversationStats = {
        total: convRow.total || 0,
        synced: convRow.synced || 0,
        unsynced: convRow.unsynced || 0,
      };

      return {
        userId: this.userId,
        actions: actionStats,
        conversations: conversationStats,
        isOnline: this.isOnline,
        isSyncing: this.isSyncing,
        timestamp: new Date().toISOString(),
      };
    } catch (error) {
      console.error('❌ Failed to get sync statistics:', error);
      return { error: String(error) };
    }
  }

  // Clean up old data
  async cleanupOldData(daysToKeep: number = 30): Promise<void> {
    try {
      if (!this.db) return;

      const cutoffTime = Date.now() - (daysToKeep * 24 * 60 * 60 * 1000);

      // Remove old completed actions
      await this.db.executeSql(
        `DELETE FROM offline_actions 
         WHERE timestamp < ? AND status = 'completed'`,
        [cutoffTime]
      );

      // Remove old synced conversations
      await this.db.executeSql(
        `DELETE FROM local_conversations 
         WHERE timestamp < ? AND synced = 1`,
        [cutoffTime]
      );

      console.log(`✅ Cleaned up data older than ${daysToKeep} days`);
    } catch (error) {
      console.error('❌ Failed to cleanup old data:', error);
    }
  }

  // Public getters
  getConnectionStatus(): boolean {
    return this.isOnline;
  }

  getSyncStatus(): boolean {
    return this.isSyncing;
  }
}

export default OfflineService;
