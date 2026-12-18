import React, { useState, useEffect, useCallback } from 'react';
import {
  View,
  Text,
  TextInput,
  Pressable,
  StyleSheet,
  FlatList,
  ActivityIndicator,
} from 'react-native';

export interface SyncTask {
  id: string;
  title: string;
}

export interface OfflineSyncQueueProps {
  isOnline: boolean;
  initialQueue?: SyncTask[];
  executeTask: (task: SyncTask) => Promise<void>;
}

export function OfflineSyncQueue(props: OfflineSyncQueueProps): React.JSX.Element {
  const { isOnline, initialQueue, executeTask } = props;
  const [queue, setQueue] = useState<SyncTask[]>(initialQueue || []);
  const [draft, setDraft] = useState<string>('');
  const [seq, setSeq] = useState<number>(1);
  const [isExecuting, setIsExecuting] = useState<boolean>(false);
  const [hasError, setHasError] = useState<boolean>(false);

  const enqueueTask = useCallback(() => {
    const trimmed = draft.trim();
    if (trimmed.length === 0) {
      return;
    }
    const newTask: SyncTask = {
      id: `local-${seq}`,
      title: trimmed,
    };
    setQueue((prev) => [...prev, newTask]);
    setDraft('');
    setSeq((prev) => prev + 1);
  }, [draft, seq]);

  const flushTask = useCallback(async () => {
    if (queue.length === 0 || !isOnline || isExecuting || hasError) {
      return;
    }

    setIsExecuting(true);
    setHasError(false);

    try {
      await executeTask(queue[0]);
      setQueue((prev) => prev.slice(1));
    } catch (error) {
      setHasError(true);
    } finally {
      setIsExecuting(false);
    }
  }, [queue, isOnline, isExecuting, hasError, executeTask]);

  useEffect(() => {
    if (isOnline && queue.length > 0 && !isExecuting && !hasError) {
      flushTask();
    }
  }, [isOnline, queue.length, isExecuting, hasError, flushTask]);

  useEffect(() => {
    if (hasError && isOnline) {
      setHasError(false);
    }
  }, [isOnline, hasError]);

  const handleRetry = () => {
    setHasError(false);
  };

  return (
    <View style={styles.container}>
      <Text testID="network-banner">{isOnline ? 'Online' : 'Offline — changes queued'}</Text>
      <Text testID="pending-count">{queue.length}</Text>

      <TextInput
        testID="task-input"
        value={draft}
        onChangeText={setDraft}
        placeholder="Enter task title"
        style={styles.input}
      />

      <Pressable testID="enqueue-btn" onPress={enqueueTask}>
        <Text style={styles.enqueueText}>Enqueue</Text>
      </Pressable>

      {isExecuting && queue.length > 0 && (
        <Text testID="syncing-label">Syncing {queue[0].title}</Text>
      )}

      {hasError && (
        <>
          <Text testID="sync-error">Sync failed</Text>
          <Pressable testID="retry-sync-btn" onPress={handleRetry}>
            <Text>Retry</Text>
          </Pressable>
        </>
      )}

      <FlatList
        data={queue}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <Text testID={`queued-item-${item.id}`}>{item.title}</Text>
        )}
      />

      {queue.length === 0 && !isExecuting && !hasError && (
        <ActivityIndicator style={styles.emptyIndicator} />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 16,
  },
  input: {
    borderWidth: 1,
    borderColor: '#ccc',
    borderRadius: 4,
    padding: 8,
    marginBottom: 12,
  },
  enqueueText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#007AFF',
  },
  emptyIndicator: {
    marginTop: 16,
  },
});