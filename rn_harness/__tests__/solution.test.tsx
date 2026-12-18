import React from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { OfflineSyncQueue, SyncTask } from '../src/solution';

describe('OfflineSyncQueue', () => {
  it('queues offline, flushes sequentially in FIFO order when online, pauses on failure, and retries', async () => {
    const executedOrder: string[] = [];
    let failSecondOnce = true;

    const executeTask = jest.fn(async (task: SyncTask) => {
      if (task.id === 'local-2' && failSecondOnce) {
        failSecondOnce = false;
        throw new Error('server timeout');
      }
      executedOrder.push(`${task.id}:${task.title}`);
    });

    const { rerender } = render(<OfflineSyncQueue isOnline={false} executeTask={executeTask} />);

    expect(screen.getByTestId('network-banner').props.children).toBe('Offline — changes queued');
    fireEvent.changeText(screen.getByTestId('task-input'), '  Upload receipt  ');
    fireEvent.press(screen.getByTestId('enqueue-btn'));
    fireEvent.changeText(screen.getByTestId('task-input'), 'Approve invoice');
    fireEvent.press(screen.getByTestId('enqueue-btn'));

    expect(String(screen.getByTestId('pending-count').props.children)).toBe('2');
    expect(screen.getByTestId('queued-item-local-1').props.children).toBe('Upload receipt');
    expect(screen.getByTestId('queued-item-local-2').props.children).toBe('Approve invoice');
    expect(executeTask).not.toHaveBeenCalled();

    // Go online -> flushes local-1, then fails on local-2 and pauses
    await act(async () => {
      rerender(<OfflineSyncQueue isOnline={true} executeTask={executeTask} />);
    });
    await act(async () => {});

    expect(executedOrder).toEqual(['local-1:Upload receipt']);
    expect(String(screen.getByTestId('pending-count').props.children)).toBe('1');
    expect(screen.getByTestId('queued-item-local-2')).toBeTruthy();
    expect(screen.getByTestId('sync-error')).toBeTruthy();

    // Press retry -> local-2 succeeds and queue empties
    await act(async () => {
      fireEvent.press(screen.getByTestId('retry-sync-btn'));
    });
    await act(async () => {});

    expect(executedOrder).toEqual(['local-1:Upload receipt', 'local-2:Approve invoice']);
    expect(String(screen.getByTestId('pending-count').props.children)).toBe('0');
    expect(screen.queryByTestId('sync-error')).toBeNull();
  });
});
