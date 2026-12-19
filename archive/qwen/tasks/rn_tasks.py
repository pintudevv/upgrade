"""10 React Native (TypeScript / TSX) evaluation tasks with hidden Jest + RNTL tests.

WARNING (DO_NOT_TRAIN):
This file is strictly part of the evaluation benchmark. Never include prompts,
tests, or harness self-check solutions from this file in LoRA training data.
"""

from __future__ import annotations

from runner.models import EvalTask

COMMON_RN_RULES = (
    "Constraints:\n"
    "- Write strict TypeScript React Native code (`src/solution.tsx`) targeting React 18 and React Native 0.76.\n"
    "- Import UI primitives ONLY from `'react'` and `'react-native'` (`View`, `Text`, `TextInput`, `Pressable`, `FlatList`, `ActivityIndicator`, `StyleSheet`, etc.).\n"
    "- NEVER use web HTML tags (`div`, `span`, `button`, `input`) or third-party packages.\n"
    "- Ensure `tsc --noEmit --strict` passes with zero `any` or type errors.\n"
    "- Return ONLY a single ```tsx ... ``` code block."
)

RN_TASKS: list[EvalTask] = [
    EvalTask(
        task_id="rn_01_otp_pin_input",
        track="react_native",
        title="Multi-Slot OTP / PIN Input with Paste Support",
        difficulty="medium",
        focus_area="TextInput control, digit filtering, paste distribution",
        prompt=(
            "Implement a controlled/self-managed React Native `OtpInput` component.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface OtpInputProps {\n"
            "  length?: number; // default: 4\n"
            "  disabled?: boolean; // default: false\n"
            "  onComplete: (code: string) => void;\n"
            "}\n\n"
            "export function OtpInput(props: OtpInputProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Render `length` (default `4`) `TextInput` elements with `testID={`otp-slot-${index}`}` (`0` to `length - 1`), `value={digits[index]}`, and `editable={!disabled}`.\n"
            "2. If `disabled` is `true`, ignore any `onChangeText` or `onKeyPress` calls.\n"
            "3. When `onChangeText(text)` fires on slot `i`:\n"
            "   - If `text === ''`, clear slot `i` (set to `''`).\n"
            "   - Otherwise strip all non-ASCII-digit characters (`[^0-9]`). If no digits remain, leave state unchanged.\n"
            "   - If 1 digit remains, place it in slot `i`.\n"
            "   - If multiple digits remain (e.g. pasted `'12-34'`), distribute them across consecutive slots `i, i + 1, ...` up to `length - 1`.\n"
            "4. When `onKeyPress` fires on slot `i` with `nativeEvent.key === 'Backspace'`, clear slot `i` if it currently has a digit.\n"
            "5. Whenever an input change causes ALL `length` slots to be filled with digits (and the resulting full code differs from the previous state), call `onComplete(fullCode)` once with the concatenated `length`-digit string.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react-native';
import { OtpInput } from '../src/solution';

describe('OtpInput', () => {
  it('filters non-digits, handles single edits, backspace, and triggers onComplete', () => {
    const onComplete = jest.fn();
    render(<OtpInput length={4} onComplete={onComplete} />);

    const s0 = screen.getByTestId('otp-slot-0');
    const s1 = screen.getByTestId('otp-slot-1');
    const s2 = screen.getByTestId('otp-slot-2');
    const s3 = screen.getByTestId('otp-slot-3');

    fireEvent.changeText(s0, 'a');
    expect(s0.props.value).toBe('');

    fireEvent.changeText(s0, '7');
    fireEvent.changeText(s1, '3');
    fireEvent.changeText(s2, '9');
    expect(onComplete).not.toHaveBeenCalled();

    fireEvent.changeText(s3, '1');
    expect(onComplete).toHaveBeenCalledTimes(1);
    expect(onComplete).toHaveBeenLastCalledWith('7391');

    // Backspace clears slot 3, then re-entering fires onComplete with new code
    fireEvent(s3, 'keyPress', { nativeEvent: { key: 'Backspace' } });
    expect(screen.getByTestId('otp-slot-3').props.value).toBe('');
    fireEvent.changeText(screen.getByTestId('otp-slot-3'), '5');
    expect(onComplete).toHaveBeenCalledTimes(2);
    expect(onComplete).toHaveBeenLastCalledWith('7395');
  });

  it('distributes pasted digits starting from target slot and respects disabled prop', () => {
    const onComplete = jest.fn();
    const { rerender } = render(<OtpInput length={4} onComplete={onComplete} />);

    fireEvent.changeText(screen.getByTestId('otp-slot-0'), '9');
    fireEvent.changeText(screen.getByTestId('otp-slot-1'), '8-4-2-99');
    expect(screen.getByTestId('otp-slot-0').props.value).toBe('9');
    expect(screen.getByTestId('otp-slot-1').props.value).toBe('8');
    expect(screen.getByTestId('otp-slot-2').props.value).toBe('4');
    expect(screen.getByTestId('otp-slot-3').props.value).toBe('2');
    expect(onComplete).toHaveBeenCalledWith('9842');

    rerender(<OtpInput length={4} disabled onComplete={onComplete} />);
    expect(screen.getByTestId('otp-slot-0').props.editable).toBe(false);
    fireEvent.changeText(screen.getByTestId('otp-slot-0'), '0');
    expect(screen.getByTestId('otp-slot-0').props.value).toBe('9');
  });
});
''',
        harness_self_check_solution=r'''import React, { useRef, useState } from 'react';
import {
  NativeSyntheticEvent,
  TextInput,
  TextInputKeyPressEventData,
  View,
} from 'react-native';

export interface OtpInputProps {
  length?: number;
  disabled?: boolean;
  onComplete: (code: string) => void;
}

export function OtpInput({
  length = 4,
  disabled = false,
  onComplete,
}: OtpInputProps): React.JSX.Element {
  const [slots, setSlots] = useState<string[]>(() => Array<string>(length).fill(''));
  const inputsRef = useRef<Array<TextInput | null>>([]);

  const commitSlots = (prev: string[], next: string[]) => {
    setSlots(next);
    const prevCode = prev.every((d) => d.length === 1) ? prev.join('') : '';
    const nextCode = next.every((d) => d.length === 1) ? next.join('') : '';
    if (nextCode.length === length && nextCode !== prevCode) {
      onComplete(nextCode);
    }
  };

  const handleChange = (index: number, raw: string) => {
    if (disabled) return;
    if (raw === '') {
      if (slots[index] === '') return;
      const next = [...slots];
      next[index] = '';
      commitSlots(slots, next);
      return;
    }
    const digits = raw.replace(/[^0-9]/g, '');
    if (digits.length === 0) return;

    const next = [...slots];
    if (digits.length === 1) {
      next[index] = digits;
      if (index + 1 < length) {
        inputsRef.current[index + 1]?.focus?.();
      }
    } else {
      for (let offset = 0; offset < digits.length && index + offset < length; offset += 1) {
        next[index + offset] = digits[offset] ?? '';
      }
    }
    commitSlots(slots, next);
  };

  const handleKeyPress = (
    index: number,
    e: NativeSyntheticEvent<TextInputKeyPressEventData>,
  ) => {
    if (disabled) return;
    if (e.nativeEvent.key === 'Backspace' && slots[index] !== '') {
      const next = [...slots];
      next[index] = '';
      commitSlots(slots, next);
    }
  };

  return (
    <View>
      {slots.map((digit, idx) => (
        <TextInput
          key={idx}
          ref={(el) => {
            inputsRef.current[idx] = el;
          }}
          testID={`otp-slot-${idx}`}
          value={digit}
          editable={!disabled}
          keyboardType="number-pad"
          onChangeText={(text) => handleChange(idx, text)}
          onKeyPress={(e) => handleKeyPress(idx, e)}
        />
      ))}
    </View>
  );
}
''',
    ),
    EvalTask(
        task_id="rn_02_debounced_search_list",
        track="react_native",
        title="Debounced Async Search List with Stale-Request Cancellation",
        difficulty="hard",
        focus_area="timers, race-condition prevention, FlatList states",
        prompt=(
            "Implement `DebouncedSearchList` that debounces user queries, prevents out-of-order async race conditions, and renders results in a `FlatList`.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface SearchItem {\n"
            "  id: string;\n"
            "  title: string;\n"
            "}\n\n"
            "export interface DebouncedSearchListProps {\n"
            "  debounceMs?: number; // default: 300\n"
            "  searchFn: (query: string) => Promise<SearchItem[]>;\n"
            "  onSelect: (item: SearchItem) => void;\n"
            "}\n\n"
            "export function DebouncedSearchList(props: DebouncedSearchListProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Always render `<TextInput testID=\"search-input\" value={query} onChangeText={...} />`.\n"
            "2. Let `trimmed = query.trim()`:\n"
            "   - When `trimmed === ''`: cancel any pending timer, ignore any in-flight responses, clear loading/error/results immediately without calling `searchFn`, and render `<Text testID=\"idle-prompt\">Type to search</Text>`.\n"
            "   - When `trimmed !== ''`: wait `debounceMs` (default `300`) after the latest keystroke before calling `searchFn(trimmed)`.\n"
            "3. While waiting for an active `searchFn` call to settle, render `<ActivityIndicator testID=\"loading-indicator\" />`.\n"
            "4. If a newer input change occurs while a previous `searchFn` promise is still pending, ignore the stale promise's resolution or rejection.\n"
            "5. If the active `searchFn` rejects, render `<Text testID=\"error-message\">Search failed</Text>`.\n"
            "6. If the active `searchFn` resolves to `[]`, render `<Text testID=\"empty-state\">No results</Text>`.\n"
            "7. If the active `searchFn` resolves to non-empty items, render a `<FlatList>` where each item renders `<Pressable testID={`result-${item.id}`} onPress={() => onSelect(item)}><Text>{item.title}</Text></Pressable>`.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { DebouncedSearchList, SearchItem } from '../src/solution';

describe('DebouncedSearchList', () => {
  beforeEach(() => {
    jest.useFakeTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('debounces input, prevents stale async overwrite, and handles empty/reset', async () => {
    let resolveFirst!: (items: SearchItem[]) => void;
    let resolveSecond!: (items: SearchItem[]) => void;

    const searchFn = jest.fn((q: string) => {
      if (q === 'ru') {
        return new Promise<SearchItem[]>((res) => {
          resolveFirst = res;
        });
      }
      return new Promise<SearchItem[]>((res) => {
        resolveSecond = res;
      });
    });
    const onSelect = jest.fn();

    render(<DebouncedSearchList debounceMs={250} searchFn={searchFn} onSelect={onSelect} />);
    expect(screen.getByTestId('idle-prompt')).toBeTruthy();

    const input = screen.getByTestId('search-input');
    fireEvent.changeText(input, 'r');
    act(() => {
      jest.advanceTimersByTime(100);
    });
    fireEvent.changeText(input, 'ru');
    act(() => {
      jest.advanceTimersByTime(250);
    });
    expect(searchFn).toHaveBeenCalledTimes(1);
    expect(searchFn).toHaveBeenLastCalledWith('ru');
    expect(screen.getByTestId('loading-indicator')).toBeTruthy();

    // User types 'rust' before 'ru' resolves
    fireEvent.changeText(input, '  rust  ');
    act(() => {
      jest.advanceTimersByTime(250);
    });
    expect(searchFn).toHaveBeenCalledTimes(2);
    expect(searchFn).toHaveBeenLastCalledWith('rust');

    // Second request resolves FIRST
    await act(async () => {
      resolveSecond([{ id: '10', title: 'Rust Book' }]);
    });
    expect(screen.getByTestId('result-10')).toBeTruthy();

    // Stale first request resolves LATER — must be ignored!
    await act(async () => {
      resolveFirst([{ id: '99', title: 'Ruby Stale' }]);
    });
    expect(screen.queryByTestId('result-99')).toBeNull();
    expect(screen.getByTestId('result-10')).toBeTruthy();

    fireEvent.press(screen.getByTestId('result-10'));
    expect(onSelect).toHaveBeenCalledWith({ id: '10', title: 'Rust Book' });

    // Clearing query resets immediately to idle without calling searchFn
    fireEvent.changeText(input, '   ');
    expect(screen.getByTestId('idle-prompt')).toBeTruthy();
    expect(searchFn).toHaveBeenCalledTimes(2);
  });

  it('displays empty-state and error-message appropriately', async () => {
    const searchFn = jest
      .fn<Promise<SearchItem[]>, [string]>()
      .mockResolvedValueOnce([])
      .mockRejectedValueOnce(new Error('network'));

    render(<DebouncedSearchList debounceMs={100} searchFn={searchFn} onSelect={jest.fn()} />);
    const input = screen.getByTestId('search-input');

    fireEvent.changeText(input, 'none');
    await act(async () => {
      jest.advanceTimersByTime(100);
    });
    expect(screen.getByTestId('empty-state')).toBeTruthy();

    fireEvent.changeText(input, 'boom');
    await act(async () => {
      jest.advanceTimersByTime(100);
    });
    expect(screen.getByTestId('error-message')).toBeTruthy();
  });
});
''',
        harness_self_check_solution=r'''import React, { useEffect, useRef, useState } from 'react';
import {
  ActivityIndicator,
  FlatList,
  Pressable,
  Text,
  TextInput,
  View,
} from 'react-native';

export interface SearchItem {
  id: string;
  title: string;
}

export interface DebouncedSearchListProps {
  debounceMs?: number;
  searchFn: (query: string) => Promise<SearchItem[]>;
  onSelect: (item: SearchItem) => void;
}

type Status = 'idle' | 'debouncing' | 'loading' | 'success' | 'error';

export function DebouncedSearchList({
  debounceMs = 300,
  searchFn,
  onSelect,
}: DebouncedSearchListProps): React.JSX.Element {
  const [query, setQuery] = useState<string>('');
  const [status, setStatus] = useState<Status>('idle');
  const [items, setItems] = useState<SearchItem[]>([]);
  const requestSeq = useRef<number>(0);

  const trimmed = query.trim();

  useEffect(() => {
    requestSeq.current += 1;
    const currentSeq = requestSeq.current;

    if (trimmed === '') {
      setStatus('idle');
      setItems([]);
      return;
    }

    setStatus('debouncing');
    const timer = setTimeout(() => {
      setStatus('loading');
      searchFn(trimmed)
        .then((res) => {
          if (requestSeq.current !== currentSeq) return;
          setItems(res);
          setStatus('success');
        })
        .catch(() => {
          if (requestSeq.current !== currentSeq) return;
          setItems([]);
          setStatus('error');
        });
    }, debounceMs);

    return () => {
      clearTimeout(timer);
    };
  }, [trimmed, debounceMs, searchFn]);

  return (
    <View>
      <TextInput testID="search-input" value={query} onChangeText={setQuery} />
      {trimmed === '' ? (
        <Text testID="idle-prompt">Type to search</Text>
      ) : status === 'loading' ? (
        <ActivityIndicator testID="loading-indicator" />
      ) : status === 'error' ? (
        <Text testID="error-message">Search failed</Text>
      ) : status === 'success' && items.length === 0 ? (
        <Text testID="empty-state">No results</Text>
      ) : status === 'success' ? (
        <FlatList
          data={items}
          keyExtractor={(item) => item.id}
          renderItem={({ item }) => (
            <Pressable testID={`result-${item.id}`} onPress={() => onSelect(item)}>
              <Text>{item.title}</Text>
            </Pressable>
          )}
        />
      ) : null}
    </View>
  );
}
''',
    ),
    EvalTask(
        task_id="rn_03_optimistic_like_button",
        track="react_native",
        title="Optimistic Like Button with Rollback & In-Flight Guard",
        difficulty="medium",
        focus_area="optimistic updates, error rollback, accessibilityState",
        prompt=(
            "Implement `OptimisticLikeButton` in React Native.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface OptimisticLikeButtonProps {\n"
            "  initialLiked: boolean;\n"
            "  initialCount: number;\n"
            "  onToggle: (nextLiked: boolean) => Promise<void>;\n"
            "}\n\n"
            "export function OptimisticLikeButton(props: OptimisticLikeButtonProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Render `<Pressable testID=\"like-button\" accessibilityRole=\"button\" accessibilityState={{ selected: liked, busy: pending }} onPress={...}>`.\n"
            "2. Inside, render `<Text testID=\"like-label\">{liked ? 'Liked' : 'Like'}</Text>` and `<Text testID=\"like-count\">{count}</Text>`.\n"
            "3. When pressed:\n"
            "   - If an async `onToggle` call is currently in-flight (`pending === true`), ignore the press completely.\n"
            "   - Otherwise immediately apply the optimistic update (`nextLiked = !liked`, `count + 1` if liking else `count - 1`), clear any previous error, set `pending = true`, and call `onToggle(nextLiked)`.\n"
            "   - If `onToggle` resolves, keep the optimistic state and set `pending = false`.\n"
            "   - If `onToggle` rejects, revert `liked` and `count` back to the pre-press state, set `pending = false`, and render `<Text testID=\"like-error\">Failed to update</Text>`.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { OptimisticLikeButton } from '../src/solution';

describe('OptimisticLikeButton', () => {
  it('applies optimistic state immediately, blocks concurrent presses, and rolls back on failure', async () => {
    let resolveToggle!: () => void;
    let rejectToggle!: (err: Error) => void;

    const onToggle = jest
      .fn<Promise<void>, [boolean]>()
      .mockImplementationOnce(
        () =>
          new Promise<void>((res) => {
            resolveToggle = res;
          }),
      )
      .mockImplementationOnce(
        () =>
          new Promise<void>((_, rej) => {
            rejectToggle = rej;
          }),
      );

    render(<OptimisticLikeButton initialLiked={false} initialCount={10} onToggle={onToggle} />);

    const btn = screen.getByTestId('like-button');
    expect(screen.getByTestId('like-label').props.children).toBe('Like');
    expect(String(screen.getByTestId('like-count').props.children)).toBe('10');

    // First press -> optimistic +1 & busy
    fireEvent.press(btn);
    expect(screen.getByTestId('like-label').props.children).toBe('Liked');
    expect(String(screen.getByTestId('like-count').props.children)).toBe('11');
    expect(screen.getByTestId('like-button').props.accessibilityState).toEqual(
      expect.objectContaining({ selected: true, busy: true }),
    );

    // Duplicate press while pending -> ignored
    fireEvent.press(screen.getByTestId('like-button'));
    expect(onToggle).toHaveBeenCalledTimes(1);
    expect(onToggle).toHaveBeenLastCalledWith(true);

    await act(async () => {
      resolveToggle();
    });
    expect(screen.getByTestId('like-button').props.accessibilityState).toEqual(
      expect.objectContaining({ selected: true, busy: false }),
    );
    expect(screen.queryByTestId('like-error')).toBeNull();

    // Second press (unlike) -> fails and rolls back to Liked / 11
    fireEvent.press(screen.getByTestId('like-button'));
    expect(screen.getByTestId('like-label').props.children).toBe('Like');
    expect(String(screen.getByTestId('like-count').props.children)).toBe('10');

    await act(async () => {
      rejectToggle(new Error('500'));
    });

    expect(screen.getByTestId('like-label').props.children).toBe('Liked');
    expect(String(screen.getByTestId('like-count').props.children)).toBe('11');
    expect(screen.getByTestId('like-error')).toBeTruthy();
  });
});
''',
        harness_self_check_solution=r'''import React, { useRef, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

export interface OptimisticLikeButtonProps {
  initialLiked: boolean;
  initialCount: number;
  onToggle: (nextLiked: boolean) => Promise<void>;
}

export function OptimisticLikeButton({
  initialLiked,
  initialCount,
  onToggle,
}: OptimisticLikeButtonProps): React.JSX.Element {
  const [liked, setLiked] = useState<boolean>(initialLiked);
  const [count, setCount] = useState<number>(initialCount);
  const [pending, setPending] = useState<boolean>(false);
  const [hasError, setHasError] = useState<boolean>(false);
  const inFlightRef = useRef<boolean>(false);

  const handlePress = () => {
    if (inFlightRef.current) return;
    inFlightRef.current = true;

    const prevLiked = liked;
    const prevCount = count;
    const nextLiked = !prevLiked;
    const nextCount = nextLiked ? prevCount + 1 : prevCount - 1;

    setLiked(nextLiked);
    setCount(nextCount);
    setHasError(false);
    setPending(true);

    onToggle(nextLiked)
      .then(() => {
        inFlightRef.current = false;
        setPending(false);
      })
      .catch(() => {
        inFlightRef.current = false;
        setLiked(prevLiked);
        setCount(prevCount);
        setPending(false);
        setHasError(true);
      });
  };

  return (
    <View>
      <Pressable
        testID="like-button"
        accessibilityRole="button"
        accessibilityState={{ selected: liked, busy: pending }}
        onPress={handlePress}
      >
        <Text testID="like-label">{liked ? 'Liked' : 'Like'}</Text>
        <Text testID="like-count">{count}</Text>
      </Pressable>
      {hasError ? <Text testID="like-error">Failed to update</Text> : null}
    </View>
  );
}
''',
    ),
    EvalTask(
        task_id="rn_04_paginated_feed",
        track="react_native",
        title="Cursor-Paginated FlatList with Deduplication & Pull-to-Refresh",
        difficulty="hard",
        focus_area="FlatList lifecycle, cursor pagination, ID deduplication",
        prompt=(
            "Implement `PaginatedFeed` using React Native's `FlatList` with cursor pagination, item deduplication, and pull-to-refresh.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface FeedPost {\n"
            "  id: string;\n"
            "  author: string;\n"
            "  body: string;\n"
            "}\n\n"
            "export interface PageResponse {\n"
            "  items: FeedPost[];\n"
            "  nextCursor: string | null;\n"
            "}\n\n"
            "export interface PaginatedFeedProps {\n"
            "  fetchPage: (cursor: string | null) => Promise<PageResponse>;\n"
            "}\n\n"
            "export function PaginatedFeed(props: PaginatedFeedProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Fetch the initial page (`fetchPage(null)`) automatically on mount.\n"
            "2. Render `<FlatList testID=\"feed-list\" data={posts} refreshing={isRefreshing} onRefresh={...} onEndReached={...} ... />`.\n"
            "3. Render each post inside `<View testID={`post-${item.id}`}><Text>{item.author}</Text><Text>{item.body}</Text></View>`.\n"
            "4. Deduplicate posts by `id` across appended pages, keeping the first occurrence in order.\n"
            "5. `onEndReached`: only call `fetchPage(nextCursor)` when `nextCursor !== null` AND no page fetch or refresh is currently in flight.\n"
            "6. `onRefresh`: set `isRefreshing = true`, call `fetchPage(null)`, and when it resolves replace the list with the deduplicated first-page items and update `nextCursor`.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { PageResponse, PaginatedFeed } from '../src/solution';

describe('PaginatedFeed', () => {
  it('loads initial page, paginates with deduplication, blocks exhausted/concurrent loads, and refreshes', async () => {
    const fetchPage = jest
      .fn<Promise<PageResponse>, [string | null]>()
      .mockResolvedValueOnce({
        items: [
          { id: 'p1', author: 'Ada', body: 'First' },
          { id: 'p2', author: 'Grace', body: 'Second' },
        ],
        nextCursor: 'c2',
      })
      .mockResolvedValueOnce({
        items: [
          { id: 'p2', author: 'Grace', body: 'Duplicate p2' },
          { id: 'p3', author: 'Linus', body: 'Third' },
        ],
        nextCursor: null,
      })
      .mockResolvedValueOnce({
        items: [{ id: 'p10', author: 'Fresh', body: 'Refreshed feed' }],
        nextCursor: 'c_fresh',
      });

    render(<PaginatedFeed fetchPage={fetchPage} />);

    // Wait for mount load
    await act(async () => {});
    expect(fetchPage).toHaveBeenCalledTimes(1);
    expect(fetchPage).toHaveBeenLastCalledWith(null);
    expect(screen.getByTestId('post-p1')).toBeTruthy();
    expect(screen.getByTestId('post-p2')).toBeTruthy();

    // Trigger onEndReached -> loads cursor 'c2' and deduplicates p2
    await act(async () => {
      fireEvent(screen.getByTestId('feed-list'), 'onEndReached');
    });
    expect(fetchPage).toHaveBeenCalledTimes(2);
    expect(fetchPage).toHaveBeenLastCalledWith('c2');
    expect(screen.getByTestId('post-p3')).toBeTruthy();
    expect(screen.getAllByTestId('post-p2')).toHaveLength(1);

    // nextCursor is now null -> further onEndReached must not call fetchPage
    await act(async () => {
      fireEvent(screen.getByTestId('feed-list'), 'onEndReached');
    });
    expect(fetchPage).toHaveBeenCalledTimes(2);

    // Pull to refresh replaces old items
    await act(async () => {
      fireEvent(screen.getByTestId('feed-list'), 'onRefresh');
    });
    expect(fetchPage).toHaveBeenCalledTimes(3);
    expect(fetchPage).toHaveBeenLastCalledWith(null);
    expect(screen.queryByTestId('post-p1')).toBeNull();
    expect(screen.getByTestId('post-p10')).toBeTruthy();
  });
});
''',
        harness_self_check_solution=r'''import React, { useCallback, useEffect, useRef, useState } from 'react';
import { FlatList, Text, View } from 'react-native';

export interface FeedPost {
  id: string;
  author: string;
  body: string;
}

export interface PageResponse {
  items: FeedPost[];
  nextCursor: string | null;
}

export interface PaginatedFeedProps {
  fetchPage: (cursor: string | null) => Promise<PageResponse>;
}

function dedupePosts(existing: FeedPost[], incoming: FeedPost[]): FeedPost[] {
  const seen = new Set<string>(existing.map((p) => p.id));
  const merged = [...existing];
  for (const item of incoming) {
    if (!seen.has(item.id)) {
      seen.add(item.id);
      merged.push(item);
    }
  }
  return merged;
}

export function PaginatedFeed({ fetchPage }: PaginatedFeedProps): React.JSX.Element {
  const [posts, setPosts] = useState<FeedPost[]>([]);
  const [nextCursor, setNextCursor] = useState<string | null>(null);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const busyRef = useRef<boolean>(false);

  useEffect(() => {
    let cancelled = false;
    busyRef.current = true;
    fetchPage(null)
      .then((res) => {
        if (cancelled) return;
        setPosts(dedupePosts([], res.items));
        setNextCursor(res.nextCursor);
      })
      .finally(() => {
        if (!cancelled) {
          busyRef.current = false;
        }
      });
    return () => {
      cancelled = true;
    };
  }, [fetchPage]);

  const handleEndReached = useCallback(() => {
    if (busyRef.current || nextCursor === null) return;
    busyRef.current = true;
    fetchPage(nextCursor)
      .then((res) => {
        setPosts((prev) => dedupePosts(prev, res.items));
        setNextCursor(res.nextCursor);
      })
      .finally(() => {
        busyRef.current = false;
      });
  }, [fetchPage, nextCursor]);

  const handleRefresh = useCallback(() => {
    if (busyRef.current) return;
    busyRef.current = true;
    setIsRefreshing(true);
    fetchPage(null)
      .then((res) => {
        setPosts(dedupePosts([], res.items));
        setNextCursor(res.nextCursor);
      })
      .finally(() => {
        busyRef.current = false;
        setIsRefreshing(false);
      });
  }, [fetchPage]);

  return (
    <FlatList
      testID="feed-list"
      data={posts}
      keyExtractor={(item) => item.id}
      refreshing={isRefreshing}
      onRefresh={handleRefresh}
      onEndReached={handleEndReached}
      renderItem={({ item }) => (
        <View testID={`post-${item.id}`}>
          <Text>{item.author}</Text>
          <Text>{item.body}</Text>
        </View>
      )}
    />
  );
}
''',
    ),
    EvalTask(
        task_id="rn_05_multi_filter_chips",
        track="react_native",
        title="Accessible Multi-Select Filter Chips with Max Cap",
        difficulty="easy",
        focus_area="controlled props, accessibilityRole/State, conditional clear action",
        prompt=(
            "Implement a controlled `FilterChipGroup` component in React Native.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface ChipOption {\n"
            "  id: string;\n"
            "  label: string;\n"
            "}\n\n"
            "export interface FilterChipGroupProps {\n"
            "  options: ChipOption[];\n"
            "  selectedIds: string[];\n"
            "  maxSelections?: number;\n"
            "  onChange: (nextSelectedIds: string[]) => void;\n"
            "}\n\n"
            "export function FilterChipGroup(props: FilterChipGroupProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. For each option, render `<Pressable testID={`chip-${option.id}`} accessibilityRole=\"checkbox\" accessibilityState={{ checked: isSelected, disabled: isDisabled }} disabled={isDisabled} onPress={...}><Text>{option.label}</Text></Pressable>`.\n"
            "2. An unselected chip is disabled (`isDisabled = true`) iff `maxSelections !== undefined && selectedIds.length >= maxSelections`. Selected chips are NEVER disabled so the user can always deselect them.\n"
            "3. Pressing a selected chip calls `onChange` with `option.id` removed from `selectedIds` (preserving order of remaining IDs).\n"
            "4. Pressing an enabled unselected chip calls `onChange([...selectedIds, option.id])`.\n"
            "5. Render `<Pressable testID=\"clear-filters\" onPress={() => onChange([])}><Text>Clear</Text></Pressable>` ONLY when `selectedIds.length > 0`.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react-native';
import { FilterChipGroup } from '../src/solution';

const OPTIONS = [
  { id: 'rust', label: 'Rust' },
  { id: 'ts', label: 'TypeScript' },
  { id: 'sql', label: 'SQL' },
];

describe('FilterChipGroup', () => {
  it('toggles chips, enforces maxSelections, and hides/shows clear-filters', () => {
    const onChange = jest.fn();
    const { rerender } = render(
      <FilterChipGroup options={OPTIONS} selectedIds={[]} maxSelections={2} onChange={onChange} />,
    );

    expect(screen.queryByTestId('clear-filters')).toBeNull();
    fireEvent.press(screen.getByTestId('chip-rust'));
    expect(onChange).toHaveBeenLastCalledWith(['rust']);

    rerender(
      <FilterChipGroup
        options={OPTIONS}
        selectedIds={['rust', 'ts']}
        maxSelections={2}
        onChange={onChange}
      />,
    );

    // Unselected 'sql' should now be disabled; selected 'rust' stays enabled
    expect(screen.getByTestId('chip-sql').props.accessibilityState).toEqual(
      expect.objectContaining({ checked: false, disabled: true }),
    );
    expect(screen.getByTestId('chip-rust').props.accessibilityState).toEqual(
      expect.objectContaining({ checked: true, disabled: false }),
    );

    onChange.mockClear();
    fireEvent.press(screen.getByTestId('chip-sql'));
    expect(onChange).not.toHaveBeenCalled();

    // Deselect 'rust'
    fireEvent.press(screen.getByTestId('chip-rust'));
    expect(onChange).toHaveBeenLastCalledWith(['ts']);

    // Clear all button exists and clears
    fireEvent.press(screen.getByTestId('clear-filters'));
    expect(onChange).toHaveBeenLastCalledWith([]);
  });
});
''',
        harness_self_check_solution=r'''import React from 'react';
import { Pressable, Text, View } from 'react-native';

export interface ChipOption {
  id: string;
  label: string;
}

export interface FilterChipGroupProps {
  options: ChipOption[];
  selectedIds: string[];
  maxSelections?: number;
  onChange: (nextSelectedIds: string[]) => void;
}

export function FilterChipGroup({
  options,
  selectedIds,
  maxSelections,
  onChange,
}: FilterChipGroupProps): React.JSX.Element {
  const limitReached = maxSelections !== undefined && selectedIds.length >= maxSelections;

  return (
    <View>
      {options.map((opt) => {
        const isSelected = selectedIds.includes(opt.id);
        const isDisabled = !isSelected && limitReached;

        const handlePress = () => {
          if (isDisabled) return;
          if (isSelected) {
            onChange(selectedIds.filter((id) => id !== opt.id));
          } else {
            onChange([...selectedIds, opt.id]);
          }
        };

        return (
          <Pressable
            key={opt.id}
            testID={`chip-${opt.id}`}
            accessibilityRole="checkbox"
            accessibilityState={{ checked: isSelected, disabled: isDisabled }}
            disabled={isDisabled}
            onPress={handlePress}
          >
            <Text>{opt.label}</Text>
          </Pressable>
        );
      })}
      {selectedIds.length > 0 ? (
        <Pressable testID="clear-filters" onPress={() => onChange([])}>
          <Text>Clear</Text>
        </Pressable>
      ) : null}
    </View>
  );
}
''',
    ),
    EvalTask(
        task_id="rn_06_countdown_resend_timer",
        track="react_native",
        title="Verification Resend Countdown Timer with Async Failure Recovery",
        difficulty="medium",
        focus_area="interval cleanup, async resend lifecycle, disabled state",
        prompt=(
            "Implement `ResendCodeTimer` for OTP verification flows.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface ResendCodeTimerProps {\n"
            "  cooldownSeconds: number;\n"
            "  onResend: () => Promise<void> | void;\n"
            "}\n\n"
            "export function ResendCodeTimer(props: ResendCodeTimerProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Start counting down every `1000` ms from `cooldownSeconds` down to `0` (clamped at `0`).\n"
            "2. Render `<Text testID=\"timer-text\">{remaining > 0 ? `Resend in ${remaining}s` : 'Ready to resend'}</Text>`.\n"
            "3. Render `<Pressable testID=\"resend-button\" disabled={isDisabled} accessibilityState={{ disabled: isDisabled }} onPress={...}><Text>Resend</Text></Pressable>`, where `isDisabled = remaining > 0 || sending`.\n"
            "4. When pressed while enabled:\n"
            "   - Set `sending = true`, clear any prior error, and await `onResend()`.\n"
            "   - If `onResend()` resolves: set `sending = false`, reset `remaining` back to `cooldownSeconds`, and resume counting down to `0`.\n"
            "   - If `onResend()` rejects/throws: set `sending = false`, keep `remaining` at `0` (so user can retry immediately), and render `<Text testID=\"resend-error\">Resend failed</Text>`.\n"
            "5. Clean up timers cleanly on unmount.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react-native';
import { ResendCodeTimer } from '../src/solution';

const textOf = (testId: string): string =>
  ([] as Array<string | number>).concat(screen.getByTestId(testId).props.children).join('');

describe('ResendCodeTimer', () => {
  beforeEach(() => {
    jest.useFakeTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('counts down to 0, keeps button enabled on failure, and restarts cooldown on success', async () => {
    const onResend = jest
      .fn<Promise<void>, []>()
      .mockRejectedValueOnce(new Error('rate limit'))
      .mockResolvedValueOnce(undefined);

    const { unmount } = render(<ResendCodeTimer cooldownSeconds={3} onResend={onResend} />);

    expect(textOf('timer-text')).toBe('Resend in 3s');
    expect(screen.getByTestId('resend-button').props.accessibilityState).toEqual(
      expect.objectContaining({ disabled: true }),
    );

    for (let tick = 0; tick < 3; tick += 1) {
      act(() => {
        jest.advanceTimersByTime(1000);
      });
    }
    expect(textOf('timer-text')).toBe('Ready to resend');
    expect(screen.getByTestId('resend-button').props.accessibilityState).toEqual(
      expect.objectContaining({ disabled: false }),
    );

    // First press fails -> stays at 0, shows resend-error
    await act(async () => {
      fireEvent.press(screen.getByTestId('resend-button'));
    });
    expect(screen.getByTestId('resend-error')).toBeTruthy();
    expect(textOf('timer-text')).toBe('Ready to resend');
    expect(screen.getByTestId('resend-button').props.accessibilityState).toEqual(
      expect.objectContaining({ disabled: false }),
    );

    // Second press succeeds -> clears error, restarts 3s countdown
    await act(async () => {
      fireEvent.press(screen.getByTestId('resend-button'));
    });
    expect(screen.queryByTestId('resend-error')).toBeNull();
    expect(textOf('timer-text')).toBe('Resend in 3s');

    act(() => {
      jest.advanceTimersByTime(1000);
    });
    expect(textOf('timer-text')).toBe('Resend in 2s');

    unmount();
  });
});
''',
        harness_self_check_solution=r'''import React, { useEffect, useState } from 'react';
import { Pressable, Text, View } from 'react-native';

export interface ResendCodeTimerProps {
  cooldownSeconds: number;
  onResend: () => Promise<void> | void;
}

export function ResendCodeTimer({
  cooldownSeconds,
  onResend,
}: ResendCodeTimerProps): React.JSX.Element {
  const [remaining, setRemaining] = useState<number>(Math.max(0, cooldownSeconds));
  const [sending, setSending] = useState<boolean>(false);
  const [hasError, setHasError] = useState<boolean>(false);

  useEffect(() => {
    if (remaining <= 0) return;
    const timer = setTimeout(() => {
      setRemaining((prev) => Math.max(0, prev - 1));
    }, 1000);
    return () => {
      clearTimeout(timer);
    };
  }, [remaining]);

  const isDisabled = remaining > 0 || sending;

  const handlePress = async () => {
    if (isDisabled) return;
    setSending(true);
    setHasError(false);
    try {
      await onResend();
      setRemaining(Math.max(0, cooldownSeconds));
    } catch {
      setHasError(true);
    } finally {
      setSending(false);
    }
  };

  return (
    <View>
      <Text testID="timer-text">
        {remaining > 0 ? `Resend in ${remaining}s` : 'Ready to resend'}
      </Text>
      <Pressable
        testID="resend-button"
        disabled={isDisabled}
        accessibilityState={{ disabled: isDisabled }}
        onPress={handlePress}
      >
        <Text>Resend</Text>
      </Pressable>
      {hasError ? <Text testID="resend-error">Resend failed</Text> : null}
    </View>
  );
}
''',
    ),
    EvalTask(
        task_id="rn_07_quantity_stepper_cart_row",
        track="react_native",
        title="Cart Item Stepper with Cents Formatting & Min-1 Remove Trigger",
        difficulty="easy",
        focus_area="currency formatting, boundary stepper rules",
        prompt=(
            "Implement `CartItemRow` in React Native.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface CartItemRowProps {\n"
            "  title: string;\n"
            "  unitPriceCents: number;\n"
            "  quantity: number;\n"
            "  minQuantity?: number; // default: 1\n"
            "  maxQuantity: number;\n"
            "  onQuantityChange: (nextQty: number) => void;\n"
            "  onRemove: () => void;\n"
            "}\n\n"
            "export function CartItemRow(props: CartItemRowProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Render `<Text testID=\"item-title\">{title}</Text>` and `<Text testID=\"qty-value\">{quantity}</Text>`.\n"
            "2. Render `<Text testID=\"line-subtotal\">{formattedSubtotal}</Text>` where `formattedSubtotal` formats `quantity * unitPriceCents` in USD cents as `$D.CC` (e.g. `2500` -> `'$25.00'`, `7` -> `'$0.07'`).\n"
            "3. Render `<Pressable testID=\"decrement-btn\" disabled={decDisabled} accessibilityState={{ disabled: decDisabled }} onPress={...}>`:\n"
            "   - If `quantity > minQuantity`: enabled; pressing calls `onQuantityChange(quantity - 1)`.\n"
            "   - If `quantity === minQuantity` and `minQuantity === 1`: enabled (`decDisabled = false`); pressing calls `onRemove()` instead of `onQuantityChange`.\n"
            "   - If `quantity <= minQuantity` and `minQuantity > 1`: disabled (`decDisabled = true`); pressing fires nothing.\n"
            "4. Render `<Pressable testID=\"increment-btn\" disabled={incDisabled} accessibilityState={{ disabled: incDisabled }} onPress={...}>`:\n"
            "   - Disabled when `quantity >= maxQuantity`, otherwise calls `onQuantityChange(quantity + 1)`.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react-native';
import { CartItemRow } from '../src/solution';

describe('CartItemRow', () => {
  it('formats cents accurately, increments/decrements within bounds, and triggers onRemove at qty=1', () => {
    const onQuantityChange = jest.fn();
    const onRemove = jest.fn();

    const { rerender } = render(
      <CartItemRow
        title="Mechanical Switch Pack"
        unitPriceCents={1205}
        quantity={2}
        maxQuantity={3}
        onQuantityChange={onQuantityChange}
        onRemove={onRemove}
      />,
    );

    expect(([] as Array<string | number>).concat(screen.getByTestId('line-subtotal').props.children).join('')).toBe('$24.10');
    fireEvent.press(screen.getByTestId('decrement-btn'));
    expect(onQuantityChange).toHaveBeenLastCalledWith(1);

    fireEvent.press(screen.getByTestId('increment-btn'));
    expect(onQuantityChange).toHaveBeenLastCalledWith(3);

    // At qty=1 with default minQuantity=1 -> decrement triggers onRemove
    rerender(
      <CartItemRow
        title="Mechanical Switch Pack"
        unitPriceCents={5}
        quantity={1}
        maxQuantity={3}
        onQuantityChange={onQuantityChange}
        onRemove={onRemove}
      />,
    );
    expect(([] as Array<string | number>).concat(screen.getByTestId('line-subtotal').props.children).join('')).toBe('$0.05');
    fireEvent.press(screen.getByTestId('decrement-btn'));
    expect(onRemove).toHaveBeenCalledTimes(1);

    // At maxQuantity=3 and minQuantity=2 -> disabled checks
    onQuantityChange.mockClear();
    onRemove.mockClear();
    rerender(
      <CartItemRow
        title="Bulk Pack"
        unitPriceCents={100}
        quantity={2}
        minQuantity={2}
        maxQuantity={2}
        onQuantityChange={onQuantityChange}
        onRemove={onRemove}
      />,
    );
    expect(screen.getByTestId('decrement-btn').props.accessibilityState).toEqual(
      expect.objectContaining({ disabled: true }),
    );
    expect(screen.getByTestId('increment-btn').props.accessibilityState).toEqual(
      expect.objectContaining({ disabled: true }),
    );
    fireEvent.press(screen.getByTestId('decrement-btn'));
    fireEvent.press(screen.getByTestId('increment-btn'));
    expect(onQuantityChange).not.toHaveBeenCalled();
    expect(onRemove).not.toHaveBeenCalled();
  });
});
''',
        harness_self_check_solution=r'''import React from 'react';
import { Pressable, Text, View } from 'react-native';

export interface CartItemRowProps {
  title: string;
  unitPriceCents: number;
  quantity: number;
  minQuantity?: number;
  maxQuantity: number;
  onQuantityChange: (nextQty: number) => void;
  onRemove: () => void;
}

function formatUsdCents(totalCents: number): string {
  const whole = Math.floor(totalCents / 100);
  const cents = Math.abs(totalCents % 100)
    .toString()
    .padStart(2, '0');
  return `$${whole}.${cents}`;
}

export function CartItemRow({
  title,
  unitPriceCents,
  quantity,
  minQuantity = 1,
  maxQuantity,
  onQuantityChange,
  onRemove,
}: CartItemRowProps): React.JSX.Element {
  const decDisabled = minQuantity > 1 && quantity <= minQuantity;
  const incDisabled = quantity >= maxQuantity;
  const subtotal = formatUsdCents(quantity * unitPriceCents);

  const handleDecrement = () => {
    if (decDisabled) return;
    if (quantity > minQuantity) {
      onQuantityChange(quantity - 1);
    } else if (quantity === minQuantity && minQuantity === 1) {
      onRemove();
    }
  };

  const handleIncrement = () => {
    if (incDisabled) return;
    onQuantityChange(quantity + 1);
  };

  return (
    <View>
      <Text testID="item-title">{title}</Text>
      <Text testID="qty-value">{quantity}</Text>
      <Text testID="line-subtotal">{subtotal}</Text>
      <Pressable
        testID="decrement-btn"
        disabled={decDisabled}
        accessibilityState={{ disabled: decDisabled }}
        onPress={handleDecrement}
      >
        <Text>-</Text>
      </Pressable>
      <Pressable
        testID="increment-btn"
        disabled={incDisabled}
        accessibilityState={{ disabled: incDisabled }}
        onPress={handleIncrement}
      >
        <Text>+</Text>
      </Pressable>
    </View>
  );
}
''',
    ),
    EvalTask(
        task_id="rn_08_form_validator_hook",
        track="react_native",
        title="Generic Type-Safe useForm Hook with Cross-Field Validation",
        difficulty="hard",
        focus_area="TypeScript generics, hooks, cross-field touched validation, async submit",
        prompt=(
            "Implement a generic, strictly typed `useForm` hook for React Native forms.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export type ValidatorFn<T> = (value: string, allValues: T) => string | null;\n\n"
            "export type ValidationRules<T extends Record<string, string>> = {\n"
            "  [K in keyof T]?: ValidatorFn<T>;\n"
            "};\n\n"
            "export interface UseFormResult<T extends Record<string, string>> {\n"
            "  values: T;\n"
            "  errors: Partial<Record<keyof T, string>>;\n"
            "  touched: Partial<Record<keyof T, boolean>>;\n"
            "  isSubmitting: boolean;\n"
            "  setFieldValue: <K extends keyof T>(field: K, value: T[K]) => void;\n"
            "  setFieldTouched: <K extends keyof T>(field: K) => void;\n"
            "  handleSubmit: (onValid: (values: T) => Promise<void> | void) => Promise<boolean>;\n"
            "  reset: () => void;\n"
            "}\n\n"
            "export function useForm<T extends Record<string, string>>(\n"
            "  initialValues: T,\n"
            "  rules: ValidationRules<T>,\n"
            "): UseFormResult<T>;\n"
            "```\n\n"
            "Specification:\n"
            "1. Initial state: `values = initialValues`, `errors = {}`, `touched = {}`, `isSubmitting = false`.\n"
            "2. `setFieldValue(field, value)` updates `values[field]` and re-validates ALL currently `touched` fields against the updated `values` (so cross-field rules like `confirmPassword` update immediately when `password` changes). Untouched fields must NOT appear in `errors`.\n"
            "3. `setFieldTouched(field)` marks `touched[field] = true` and validates all touched fields against current `values`.\n"
            "4. When a validator returns `null`, omit or delete that key from `errors` (do not leave `undefined` or empty strings if checking `Object.keys(errors)`).\n"
            "5. `handleSubmit(onValid)` marks EVERY key in `values` as touched and validates EVERY field in `rules`:\n"
            "   - If any field has an error, update `errors` and resolve `false` without calling `onValid`.\n"
            "   - If all fields are valid, set `isSubmitting = true`, `await onValid(values)` inside `try / finally` so `isSubmitting` ALWAYS resets to `false` even if `onValid` rejects, and resolve `true` when `onValid` succeeds (rethrow if `onValid` rejects).\n"
            "6. `reset()` restores `initialValues`, `errors = {}`, `touched = {}`, `isSubmitting = false`.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import { act, renderHook } from '@testing-library/react-native';
import { useForm } from '../src/solution';

interface SignupFields extends Record<string, string> {
  email: string;
  password: string;
  confirm: string;
}

describe('useForm', () => {
  const initial: SignupFields = { email: '', password: '', confirm: '' };
  const rules = {
    email: (v: string) => (v.includes('@') ? null : 'Invalid email'),
    password: (v: string) => (v.length >= 6 ? null : 'Too short'),
    confirm: (v: string, all: SignupFields) => (v === all.password ? null : 'Mismatch'),
  };

  it('validates only touched fields including cross-field dependencies, handles submit & reset', async () => {
    const { result } = renderHook(() => useForm<SignupFields>(initial, rules));

    // Untouched edit does not populate errors
    act(() => {
      result.current.setFieldValue('password', 'secret123');
      result.current.setFieldValue('confirm', 'secret123');
    });
    expect(result.current.errors).toEqual({});

    // Touch confirm (currently valid), then change password -> cross-field confirm error must appear!
    act(() => {
      result.current.setFieldTouched('confirm');
    });
    expect(result.current.errors).toEqual({});

    act(() => {
      result.current.setFieldValue('password', 'changed999');
    });
    expect(result.current.errors).toEqual({ confirm: 'Mismatch' });

    // Submit while email & confirm are invalid -> returns false, touches all
    const onValid = jest.fn();
    let ok = true;
    await act(async () => {
      ok = await result.current.handleSubmit(onValid);
    });
    expect(ok).toBe(false);
    expect(onValid).not.toHaveBeenCalled();
    expect(result.current.errors).toEqual({
      email: 'Invalid email',
      confirm: 'Mismatch',
    });

    // Fix fields -> submit succeeds
    act(() => {
      result.current.setFieldValue('email', 'dev@local.test');
      result.current.setFieldValue('confirm', 'changed999');
    });
    expect(result.current.errors).toEqual({});

    await act(async () => {
      ok = await result.current.handleSubmit(async (vals) => {
        onValid(vals);
      });
    });
    expect(ok).toBe(true);
    expect(result.current.isSubmitting).toBe(false);
    expect(onValid).toHaveBeenCalledWith({
      email: 'dev@local.test',
      password: 'changed999',
      confirm: 'changed999',
    });

    // Reset clears everything
    act(() => {
      result.current.reset();
    });
    expect(result.current.values).toEqual(initial);
    expect(result.current.touched).toEqual({});
    expect(result.current.errors).toEqual({});
  });
});
''',
        harness_self_check_solution=r'''import { useCallback, useRef, useState } from 'react';

export type ValidatorFn<T> = (value: string, allValues: T) => string | null;

export type ValidationRules<T extends Record<string, string>> = {
  [K in keyof T]?: ValidatorFn<T>;
};

export interface UseFormResult<T extends Record<string, string>> {
  values: T;
  errors: Partial<Record<keyof T, string>>;
  touched: Partial<Record<keyof T, boolean>>;
  isSubmitting: boolean;
  setFieldValue: <K extends keyof T>(field: K, value: T[K]) => void;
  setFieldTouched: <K extends keyof T>(field: K) => void;
  handleSubmit: (onValid: (values: T) => Promise<void> | void) => Promise<boolean>;
  reset: () => void;
}

export function useForm<T extends Record<string, string>>(
  initialValues: T,
  rules: ValidationRules<T>,
): UseFormResult<T> {
  const [values, setValues] = useState<T>(initialValues);
  const [touched, setTouched] = useState<Partial<Record<keyof T, boolean>>>({});
  const [errors, setErrors] = useState<Partial<Record<keyof T, string>>>({});
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  const valuesRef = useRef<T>(values);
  valuesRef.current = values;
  const touchedRef = useRef<Partial<Record<keyof T, boolean>>>(touched);
  touchedRef.current = touched;

  const computeErrors = useCallback(
    (nextValues: T, nextTouched: Partial<Record<keyof T, boolean>>) => {
      const nextErrors: Partial<Record<keyof T, string>> = {};
      for (const key of Object.keys(nextValues) as Array<keyof T>) {
        if (!nextTouched[key]) continue;
        const validator = rules[key];
        if (validator) {
          const msg = validator(nextValues[key], nextValues);
          if (msg !== null) {
            nextErrors[key] = msg;
          }
        }
      }
      return nextErrors;
    },
    [rules],
  );

  const setFieldValue = useCallback(
    <K extends keyof T>(field: K, value: T[K]) => {
      const nextValues = { ...valuesRef.current, [field]: value };
      valuesRef.current = nextValues;
      setValues(nextValues);
      setErrors(computeErrors(nextValues, touchedRef.current));
    },
    [computeErrors],
  );

  const setFieldTouched = useCallback(
    <K extends keyof T>(field: K) => {
      const nextTouched = { ...touchedRef.current, [field]: true };
      touchedRef.current = nextTouched;
      setTouched(nextTouched);
      setErrors(computeErrors(valuesRef.current, nextTouched));
    },
    [computeErrors],
  );

  const handleSubmit = useCallback(
    async (onValid: (vals: T) => Promise<void> | void): Promise<boolean> => {
      const currentValues = valuesRef.current;
      const allTouched: Partial<Record<keyof T, boolean>> = {};
      for (const key of Object.keys(currentValues) as Array<keyof T>) {
        allTouched[key] = true;
      }
      touchedRef.current = allTouched;
      setTouched(allTouched);

      const nextErrors = computeErrors(currentValues, allTouched);
      setErrors(nextErrors);
      if (Object.keys(nextErrors).length > 0) {
        return false;
      }

      setIsSubmitting(true);
      try {
        await onValid(currentValues);
        return true;
      } finally {
        setIsSubmitting(false);
      }
    },
    [computeErrors],
  );

  const reset = useCallback(() => {
    valuesRef.current = initialValues;
    touchedRef.current = {};
    setValues(initialValues);
    setTouched({});
    setErrors({});
    setIsSubmitting(false);
  }, [initialValues]);

  return {
    values,
    errors,
    touched,
    isSubmitting,
    setFieldValue,
    setFieldTouched,
    handleSubmit,
    reset,
  };
}
''',
    ),
    EvalTask(
        task_id="rn_09_collapsible_accordion",
        track="react_native",
        title="Accessible Single & Multi-Mode Collapsible Accordion",
        difficulty="medium",
        focus_area="single vs multiple expansion state, disabled sections, section-order output",
        prompt=(
            "Implement an accessible `Accordion` component in React Native supporting single-expand and multi-expand modes.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface AccordionSection {\n"
            "  id: string;\n"
            "  title: string;\n"
            "  content: string;\n"
            "  disabled?: boolean;\n"
            "}\n\n"
            "export interface AccordionProps {\n"
            "  sections: AccordionSection[];\n"
            "  allowMultiple?: boolean; // default: false\n"
            "  defaultExpandedIds?: string[]; // default: []\n"
            "  onExpandedChange?: (expandedIds: string[]) => void;\n"
            "}\n\n"
            "export function Accordion(props: AccordionProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Initial expanded IDs: filter `defaultExpandedIds` to IDs that exist in `sections` and do NOT have `disabled: true`. If `allowMultiple` is `false` (default) and multiple valid IDs remain, keep ONLY the first one (ordered as they appear in `sections`).\n"
            "2. For each section, render header `<Pressable testID={`accordion-header-${sec.id}`} accessibilityRole=\"button\" accessibilityState={{ expanded: isExpanded, disabled: Boolean(sec.disabled) }} disabled={Boolean(sec.disabled)} onPress={...}><Text>{sec.title}</Text></Pressable>`.\n"
            "3. Render panel `<View testID={`accordion-panel-${sec.id}`}><Text>{sec.content}</Text></View>` ONLY when `isExpanded` is `true`.\n"
            "4. Pressing a disabled header is a no-op.\n"
            "5. Pressing an enabled header toggles that section:\n"
            "   - If `allowMultiple === false`: expanding a section collapses any other expanded section; collapsing an already-expanded section leaves none expanded.\n"
            "   - If `allowMultiple === true`: toggles only that section.\n"
            "   - Call `onExpandedChange?.(nextIds)` where `nextIds` is ordered according to the section order in `sections`.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react-native';
import { Accordion } from '../src/solution';

const SECTIONS = [
  { id: 's1', title: 'Shipping', content: 'Ships in 2 days' },
  { id: 's2', title: 'Returns', content: '30-day returns' },
  { id: 's3', title: 'VIP', content: 'Locked content', disabled: true },
];

describe('Accordion', () => {
  it('enforces single-expand mode, ignores disabled sections, and unmounts collapsed panels', () => {
    const onChange = jest.fn();
    render(
      <Accordion
        sections={SECTIONS}
        allowMultiple={false}
        defaultExpandedIds={['s3', 's2', 's1']}
        onExpandedChange={onChange}
      />,
    );

    // s3 is disabled; between s1 and s2, s1 appears first in sections
    expect(screen.getByTestId('accordion-panel-s1')).toBeTruthy();
    expect(screen.queryByTestId('accordion-panel-s2')).toBeNull();
    expect(screen.queryByTestId('accordion-panel-s3')).toBeNull();

    // Disabled s3 ignores press
    fireEvent.press(screen.getByTestId('accordion-header-s3'));
    expect(onChange).not.toHaveBeenCalled();

    // Expanding s2 collapses s1
    fireEvent.press(screen.getByTestId('accordion-header-s2'));
    expect(screen.queryByTestId('accordion-panel-s1')).toBeNull();
    expect(screen.getByTestId('accordion-panel-s2')).toBeTruthy();
    expect(onChange).toHaveBeenLastCalledWith(['s2']);

    // Collapsing s2 leaves empty
    fireEvent.press(screen.getByTestId('accordion-header-s2'));
    expect(screen.queryByTestId('accordion-panel-s2')).toBeNull();
    expect(onChange).toHaveBeenLastCalledWith([]);
  });

  it('supports allowMultiple and emits IDs in section order', () => {
    const onChange = jest.fn();
    render(<Accordion sections={SECTIONS} allowMultiple onExpandedChange={onChange} />);

    fireEvent.press(screen.getByTestId('accordion-header-s2'));
    fireEvent.press(screen.getByTestId('accordion-header-s1'));
    expect(onChange).toHaveBeenLastCalledWith(['s1', 's2']);
    expect(screen.getByTestId('accordion-panel-s1')).toBeTruthy();
    expect(screen.getByTestId('accordion-panel-s2')).toBeTruthy();
  });
});
''',
        harness_self_check_solution=r'''import React, { useState } from 'react';
import { Pressable, Text, View } from 'react-native';

export interface AccordionSection {
  id: string;
  title: string;
  content: string;
  disabled?: boolean;
}

export interface AccordionProps {
  sections: AccordionSection[];
  allowMultiple?: boolean;
  defaultExpandedIds?: string[];
  onExpandedChange?: (expandedIds: string[]) => void;
}

export function Accordion({
  sections,
  allowMultiple = false,
  defaultExpandedIds = [],
  onExpandedChange,
}: AccordionProps): React.JSX.Element {
  const [expandedSet, setExpandedSet] = useState<Set<string>>(() => {
    const requested = new Set(defaultExpandedIds);
    const validOrdered = sections
      .filter((s) => !s.disabled && requested.has(s.id))
      .map((s) => s.id);
    if (!allowMultiple) {
      return new Set(validOrdered.slice(0, 1));
    }
    return new Set(validOrdered);
  });

  const handleToggle = (sec: AccordionSection) => {
    if (sec.disabled) return;
    const next = new Set(expandedSet);
    if (next.has(sec.id)) {
      next.delete(sec.id);
    } else {
      if (!allowMultiple) {
        next.clear();
      }
      next.add(sec.id);
    }
    setExpandedSet(next);
    const orderedIds = sections.filter((s) => next.has(s.id)).map((s) => s.id);
    onExpandedChange?.(orderedIds);
  };

  return (
    <View>
      {sections.map((sec) => {
        const isExpanded = expandedSet.has(sec.id);
        const isDisabled = Boolean(sec.disabled);
        return (
          <View key={sec.id}>
            <Pressable
              testID={`accordion-header-${sec.id}`}
              accessibilityRole="button"
              accessibilityState={{ expanded: isExpanded, disabled: isDisabled }}
              disabled={isDisabled}
              onPress={() => handleToggle(sec)}
            >
              <Text>{sec.title}</Text>
            </Pressable>
            {isExpanded ? (
              <View testID={`accordion-panel-${sec.id}`}>
                <Text>{sec.content}</Text>
              </View>
            ) : null}
          </View>
        );
      })}
    </View>
  );
}
''',
    ),
    EvalTask(
        task_id="rn_10_offline_sync_queue",
        track="react_native",
        title="Offline FIFO Mutation Queue with Auto-Flush & Error Retry",
        difficulty="hard",
        focus_area="async FIFO queue machine, online transitions, error pause/retry",
        prompt=(
            "Implement `OfflineSyncQueue` that queues user tasks while offline and sequentially flushes them in FIFO order when online.\n\n"
            "Required exports:\n"
            "```tsx\n"
            "export interface SyncTask {\n"
            "  id: string;\n"
            "  title: string;\n"
            "}\n\n"
            "export interface OfflineSyncQueueProps {\n"
            "  isOnline: boolean;\n"
            "  initialQueue?: SyncTask[];\n"
            "  executeTask: (task: SyncTask) => Promise<void>;\n"
            "}\n\n"
            "export function OfflineSyncQueue(props: OfflineSyncQueueProps): React.JSX.Element;\n"
            "```\n\n"
            "Specification:\n"
            "1. Render `<Text testID=\"network-banner\">{isOnline ? 'Online' : 'Offline — changes queued'}</Text>` and `<Text testID=\"pending-count\">{queue.length}</Text>`.\n"
            "2. Render `<TextInput testID=\"task-input\" value={draft} onChangeText={setDraft} />` and `<Pressable testID=\"enqueue-btn\" onPress={...}>`:\n"
            "   - Pressing `enqueue-btn` trims `draft`. If empty, do nothing.\n"
            "   - Otherwise append `{ id: `local-${seq}`, title: trimmed }` where `seq` starts at `1` (`local-1`, `local-2`, ...) and clear `draft` to `''`.\n"
            "3. Render each remaining task in `queue` as `<Text testID={`queued-item-${task.id}`}>{task.title}</Text>`.\n"
            "4. Sequential FIFO auto-flush:\n"
            "   - Whenever `isOnline === true`, `queue.length > 0`, no task is currently executing, and the queue is NOT paused by an error, execute `queue[0]` via `executeTask(queue[0])`.\n"
            "   - While `queue[0]` is executing, render `<Text testID=\"syncing-label\">{`Syncing ${queue[0].title}`}</Text>`.\n"
            "   - When `executeTask` resolves, remove that task from `queue` and automatically continue flushing the next head task (if still `isOnline`).\n"
            "   - If `executeTask` rejects, keep the failed task at `queue[0]`, pause auto-flushing, render `<Text testID=\"sync-error\">Sync failed</Text>`, and render `<Pressable testID=\"retry-sync-btn\" onPress={...}><Text>Retry</Text></Pressable>`.\n"
            "   - Pressing `retry-sync-btn` clears the error pause and resumes flushing (if `isOnline`). Switching `isOnline` from `false` to `true` also clears any prior error pause and resumes flushing.\n\n"
            + COMMON_RN_RULES
        ),
        hidden_tests=r'''import React from 'react';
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
''',
        harness_self_check_solution=r'''import React, { useEffect, useRef, useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';

export interface SyncTask {
  id: string;
  title: string;
}

export interface OfflineSyncQueueProps {
  isOnline: boolean;
  initialQueue?: SyncTask[];
  executeTask: (task: SyncTask) => Promise<void>;
}

export function OfflineSyncQueue({
  isOnline,
  initialQueue = [],
  executeTask,
}: OfflineSyncQueueProps): React.JSX.Element {
  const [queue, setQueue] = useState<SyncTask[]>(initialQueue);
  const [draft, setDraft] = useState<string>('');
  const [syncingTask, setSyncingTask] = useState<SyncTask | null>(null);
  const [pausedWithError, setPausedWithError] = useState<boolean>(false);

  const seqRef = useRef<number>(1);
  const runningRef = useRef<boolean>(false);
  const prevOnlineRef = useRef<boolean>(isOnline);

  useEffect(() => {
    if (!prevOnlineRef.current && isOnline) {
      setPausedWithError(false);
    }
    prevOnlineRef.current = isOnline;
  }, [isOnline]);

  const headTask = queue[0];

  useEffect(() => {
    if (!isOnline || pausedWithError || runningRef.current || !headTask) {
      return;
    }
    runningRef.current = true;
    setSyncingTask(headTask);

    executeTask(headTask)
      .then(() => {
        runningRef.current = false;
        setSyncingTask(null);
        setQueue((prev) => prev.filter((item) => item.id !== headTask.id));
      })
      .catch(() => {
        runningRef.current = false;
        setSyncingTask(null);
        setPausedWithError(true);
      });
  }, [isOnline, pausedWithError, headTask, executeTask]);

  const handleEnqueue = () => {
    const trimmed = draft.trim();
    if (trimmed === '') return;
    const id = `local-${seqRef.current}`;
    seqRef.current += 1;
    setQueue((prev) => [...prev, { id, title: trimmed }]);
    setDraft('');
  };

  const handleRetry = () => {
    setPausedWithError(false);
  };

  return (
    <View>
      <Text testID="network-banner">
        {isOnline ? 'Online' : 'Offline — changes queued'}
      </Text>
      <Text testID="pending-count">{queue.length}</Text>
      <TextInput testID="task-input" value={draft} onChangeText={setDraft} />
      <Pressable testID="enqueue-btn" onPress={handleEnqueue}>
        <Text>Enqueue</Text>
      </Pressable>
      {syncingTask ? (
        <Text testID="syncing-label">{`Syncing ${syncingTask.title}`}</Text>
      ) : null}
      {pausedWithError ? (
        <View>
          <Text testID="sync-error">Sync failed</Text>
          <Pressable testID="retry-sync-btn" onPress={handleRetry}>
            <Text>Retry</Text>
          </Pressable>
        </View>
      ) : null}
      {queue.map((task) => (
        <Text key={task.id} testID={`queued-item-${task.id}`}>
          {task.title}
        </Text>
      ))}
    </View>
  );
}
''',
    ),
]
