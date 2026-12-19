"""10 Rust evaluation tasks with hidden Cargo unit tests.

WARNING (DO_NOT_TRAIN):
This file is strictly part of the evaluation benchmark. Never include prompts,
tests, or harness self-check solutions from this file in LoRA training data.
"""

from __future__ import annotations

from runner.models import EvalTask

COMMON_RUST_RULES = (
    "Constraints:\n"
    "- Use ONLY the Rust standard library (`std`). Do NOT import external crates.\n"
    "- Write complete, compilable Rust 2021 library code (`src/lib.rs`).\n"
    "- Do NOT include a `main` function.\n"
    "- Return ONLY a single ```rust ... ``` code block."
)

RUST_TASKS: list[EvalTask] = [
    EvalTask(
        task_id="rust_01_lru_cache",
        track="rust",
        title="Generic LRU Cache",
        difficulty="medium",
        focus_area="ownership, HashMap + ordering",
        prompt=(
            "Implement a generic fixed-capacity Least Recently Used (LRU) cache in Rust.\n\n"
            "Required public API:\n"
            "```rust\n"
            "use std::hash::Hash;\n\n"
            "pub struct LruCache<K, V> {\n"
            "    // fields\n"
            "}\n\n"
            "impl<K: Eq + Hash + Clone, V> LruCache<K, V> {\n"
            "    /// Panics if `capacity == 0`.\n"
            "    pub fn new(capacity: usize) -> Self;\n"
            "    pub fn len(&self) -> usize;\n"
            "    pub fn is_empty(&self) -> bool;\n"
            "    /// Returns a shared reference to the value and marks `key` as most-recently used.\n"
            "    pub fn get(&mut self, key: &K) -> Option<&V>;\n"
            "    /// Inserts or updates `(key, value)` and marks `key` as most-recently used.\n"
            "    /// If `key` already existed, updates its value in place and returns `Some(old_value)`.\n"
            "    /// If `key` is new and the cache is at capacity, evicts the least-recently-used entry and returns `None`.\n"
            "    pub fn put(&mut self, key: K, value: V) -> Option<V>;\n"
            "}\n"
            "```\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    #[should_panic]
    fn zero_capacity_panics() {
        let _cache: LruCache<i32, i32> = LruCache::new(0);
    }

    #[test]
    fn basic_put_get_and_eviction() {
        let mut cache = LruCache::new(2);
        assert!(cache.is_empty());
        assert_eq!(cache.len(), 0);

        assert_eq!(cache.put("a", 1), None);
        assert_eq!(cache.put("b", 2), None);
        assert_eq!(cache.len(), 2);

        // Touch "a" so "b" becomes LRU
        assert_eq!(cache.get(&"a"), Some(&1));

        // Insert "c" -> evicts "b"
        assert_eq!(cache.put("c", 3), None);
        assert_eq!(cache.len(), 2);
        assert_eq!(cache.get(&"b"), None);
        assert_eq!(cache.get(&"a"), Some(&1));
        assert_eq!(cache.get(&"c"), Some(&3));
    }

    #[test]
    fn update_existing_refreshes_recency_without_eviction() {
        let mut cache = LruCache::new(2);
        cache.put(10, String::from("ten"));
        cache.put(20, String::from("twenty"));

        // Update 10 -> 10 becomes MRU, 20 becomes LRU
        let old = cache.put(10, String::from("TEN"));
        assert_eq!(old.as_deref(), Some("ten"));
        assert_eq!(cache.len(), 2);

        // Insert 30 -> should evict 20, keeping 10
        assert_eq!(cache.put(30, String::from("thirty")), None);
        assert_eq!(cache.get(&20), None);
        assert_eq!(cache.get(&10).map(String::as_str), Some("TEN"));
        assert_eq!(cache.get(&30).map(String::as_str), Some("thirty"));
    }

    #[test]
    fn capacity_one_edge_case() {
        let mut cache = LruCache::new(1);
        assert_eq!(cache.put(1, 100), None);
        assert_eq!(cache.put(1, 101), Some(100));
        assert_eq!(cache.put(2, 200), None);
        assert_eq!(cache.get(&1), None);
        assert_eq!(cache.get(&2), Some(&200));
    }
}
''',
        harness_self_check_solution=r'''
use std::collections::{HashMap, VecDeque};
use std::hash::Hash;

pub struct LruCache<K, V> {
    capacity: usize,
    map: HashMap<K, V>,
    order: VecDeque<K>,
}

impl<K: Eq + Hash + Clone, V> LruCache<K, V> {
    pub fn new(capacity: usize) -> Self {
        assert!(capacity > 0, "capacity must be greater than 0");
        Self {
            capacity,
            map: HashMap::with_capacity(capacity),
            order: VecDeque::with_capacity(capacity),
        }
    }

    pub fn len(&self) -> usize {
        self.map.len()
    }

    pub fn is_empty(&self) -> bool {
        self.map.is_empty()
    }

    fn touch(&mut self, key: &K) {
        if let Some(pos) = self.order.iter().position(|k| k == key) {
            if let Some(k) = self.order.remove(pos) {
                self.order.push_back(k);
            }
        }
    }

    pub fn get(&mut self, key: &K) -> Option<&V> {
        if self.map.contains_key(key) {
            self.touch(key);
            self.map.get(key)
        } else {
            None
        }
    }

    pub fn put(&mut self, key: K, value: V) -> Option<V> {
        if let Some(old) = self.map.insert(key.clone(), value) {
            self.touch(&key);
            return Some(old);
        }
        if self.order.len() == self.capacity {
            if let Some(lru_key) = self.order.pop_front() {
                self.map.remove(&lru_key);
            }
        }
        self.order.push_back(key);
        None
    }
}
''',
    ),
    EvalTask(
        task_id="rust_02_zero_copy_kv_parser",
        track="rust",
        title="Zero-Copy Key-Value Config Parser",
        difficulty="medium",
        focus_area="lifetimes, string slicing, error enums",
        prompt=(
            "Implement a zero-copy key-value configuration parser that borrows string slices directly from `input`.\n\n"
            "Required public API:\n"
            "```rust\n"
            "#[derive(Debug, PartialEq, Eq)]\n"
            "pub enum ParseError {\n"
            "    MissingEquals(usize),\n"
            "    EmptyKey(usize),\n"
            "    UnclosedQuote(usize),\n"
            "    TrailingCharacters(usize),\n"
            "}\n\n"
            "pub fn parse_kv_config<'a>(input: &'a str) -> Result<Vec<(&'a str, &'a str)>, ParseError>;\n"
            "```\n\n"
            "Specification:\n"
            "1. Process `input` line by line using 1-based line numbers (split on `'\\n'`, stripping a trailing `'\\r'` if present).\n"
            "2. Trim ASCII whitespace from the line. Skip empty lines and comment lines that start with `'#'`.\n"
            "3. Split each remaining line on the FIRST `'='`. If `'='` is missing, return `Err(ParseError::MissingEquals(line_no))`.\n"
            "4. `key` is the ASCII-trimmed slice before `'='`. If `key` is empty, return `Err(ParseError::EmptyKey(line_no))`.\n"
            "5. Let `rest` be the ASCII-trimmed slice after `'='`:\n"
            "   - If `rest` starts with `'\"'`, it is a double-quoted value (no backslash escaping). Find the closing `'\"'`. "
            "If missing, return `Err(ParseError::UnclosedQuote(line_no))`. The value is the slice strictly inside the quotes. "
            "After the closing `'\"'`, allow only optional ASCII whitespace or an inline comment starting with `'#'`; "
            "if any other characters appear, return `Err(ParseError::TrailingCharacters(line_no))`.\n"
            "   - Otherwise (unquoted), strip any inline comment starting at the first `'#'`, trim ASCII whitespace, and use the resulting slice (which may be `\"\"`).\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    fn parses_comments_quotes_and_borrows_zero_copy() {
        let raw = String::from(
            "# Global config\r\n\
             host = 127.0.0.1 # loopback\n\
             port = 8080\n\
             \n\
             greeting = \"hello # not a comment\"   # inline comment ok\n\
             empty_val =   \n\
             empty_quoted = \"\"\n",
        );
        let pairs = parse_kv_config(&raw).expect("valid config");
        assert_eq!(
            pairs,
            vec![
                ("host", "127.0.0.1"),
                ("port", "8080"),
                ("greeting", "hello # not a comment"),
                ("empty_val", ""),
                ("empty_quoted", ""),
            ]
        );
        // Verify returned slices actually point inside `raw`'s allocation
        let raw_range = raw.as_ptr() as usize..raw.as_ptr() as usize + raw.len();
        assert!(raw_range.contains(&(pairs[0].0.as_ptr() as usize)));
        assert!(raw_range.contains(&(pairs[2].1.as_ptr() as usize)));
    }

    #[test]
    fn reports_exact_1_based_error_lines() {
        assert_eq!(
            parse_kv_config("a = 1\n\nbad_line_without_eq\n"),
            Err(ParseError::MissingEquals(3))
        );
        assert_eq!(
            parse_kv_config("a = 1\n   = val\n"),
            Err(ParseError::EmptyKey(2))
        );
        assert_eq!(
            parse_kv_config("k = \"unterminated\n"),
            Err(ParseError::UnclosedQuote(1))
        );
        assert_eq!(
            parse_kv_config("ok = 1\nk = \"closed\" extra\n"),
            Err(ParseError::TrailingCharacters(2))
        );
    }
}
''',
        harness_self_check_solution=r'''
#[derive(Debug, PartialEq, Eq)]
pub enum ParseError {
    MissingEquals(usize),
    EmptyKey(usize),
    UnclosedQuote(usize),
    TrailingCharacters(usize),
}

pub fn parse_kv_config<'a>(input: &'a str) -> Result<Vec<(&'a str, &'a str)>, ParseError> {
    let mut out = Vec::new();
    for (idx, raw_line) in input.split('\n').enumerate() {
        let line_no = idx + 1;
        let line = raw_line.strip_suffix('\r').unwrap_or(raw_line).trim_ascii();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let Some(eq_pos) = line.find('=') else {
            return Err(ParseError::MissingEquals(line_no));
        };
        let key = line[..eq_pos].trim_ascii();
        if key.is_empty() {
            return Err(ParseError::EmptyKey(line_no));
        }
        let rest = line[eq_pos + 1..].trim_ascii();
        let value = if let Some(after_open) = rest.strip_prefix('"') {
            let Some(close_pos) = after_open.find('"') else {
                return Err(ParseError::UnclosedQuote(line_no));
            };
            let quoted_val = &after_open[..close_pos];
            let trailing = after_open[close_pos + 1..].trim_ascii();
            if !trailing.is_empty() && !trailing.starts_with('#') {
                return Err(ParseError::TrailingCharacters(line_no));
            }
            quoted_val
        } else {
            let without_comment = match rest.find('#') {
                Some(hash_pos) => &rest[..hash_pos],
                None => rest,
            };
            without_comment.trim_ascii()
        };
        out.push((key, value));
    }
    Ok(out)
}
''',
    ),
    EvalTask(
        task_id="rust_03_token_bucket",
        track="rust",
        title="Exact Sub-Millisecond Token Bucket Rate Limiter",
        difficulty="medium",
        focus_area="integer arithmetic, precision, state tracking",
        prompt=(
            "Implement a per-client Token Bucket rate limiter using exact integer math (no floating-point drift).\n\n"
            "Required public API:\n"
            "```rust\n"
            "pub struct RateLimiter {\n"
            "    // fields\n"
            "}\n\n"
            "impl RateLimiter {\n"
            "    /// Panics if `capacity == 0` or `refill_per_sec == 0`.\n"
            "    pub fn new(capacity: u32, refill_per_sec: u32) -> Self;\n\n"
            "    /// Attempts to consume `cost` tokens for `client_id` at timestamp `now_ms`.\n"
            "    /// - New clients start at full `capacity` at their first `now_ms`.\n"
            "    /// - Tokens refill continuously at `refill_per_sec` tokens per 1000 ms, capped at `capacity`.\n"
            "    ///   Preserve fractional token progress across calls (e.g. tracking milli-tokens).\n"
            "    /// - If `now_ms` is earlier than the client's last timestamp, treat elapsed time as 0 and keep the last timestamp.\n"
            "    /// - If `cost > capacity`, do NOT consume tokens; return `Err(u64::MAX)`.\n"
            "    /// - If enough tokens exist, deduct `cost` and return `Ok(remaining_whole_tokens)`.\n"
            "    /// - Otherwise, do NOT deduct tokens (keep refilled balance & updated timestamp) and return `Err(retry_after_ms)`,\n"
            "    ///   the minimum whole milliseconds needed until available tokens reach `cost` (rounded up).\n"
            "    pub fn check(&mut self, client_id: &str, now_ms: u64, cost: u32) -> Result<u32, u64>;\n"
            "}\n"
            "```\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    #[should_panic]
    fn invalid_config_panics() {
        let _ = RateLimiter::new(0, 10);
    }

    #[test]
    fn fractional_refill_and_exact_retry_after() {
        // Capacity 5 tokens, refill 2 tokens/sec (1 token every 500 ms)
        let mut limiter = RateLimiter::new(5, 2);

        // t=1000: consume all 5 tokens -> 0 left
        assert_eq!(limiter.check("alice", 1000, 5), Ok(0));

        // t=1200 (+200ms -> 0.4 tokens). Need 2 tokens -> missing 1.6 tokens -> 800ms
        assert_eq!(limiter.check("alice", 1200, 2), Err(800));

        // t=1500 (+300ms more -> total 0.4 + 0.6 = 1.0 token!). Fractional progress must not be lost!
        assert_eq!(limiter.check("alice", 1500, 1), Ok(0));

        // Out-of-order timestamp t=1400 must not roll backward or panic
        assert_eq!(limiter.check("alice", 1400, 1), Err(500));

        // Cost exceeding capacity returns u64::MAX without draining
        assert_eq!(limiter.check("bob", 1000, 6), Err(u64::MAX));
        assert_eq!(limiter.check("bob", 1000, 5), Ok(0));
    }

    #[test]
    fn ceiling_retry_rounding_and_cap() {
        // Capacity 10, refill 3 tokens/sec (3 milli-tokens / ms)
        let mut limiter = RateLimiter::new(10, 3);
        assert_eq!(limiter.check("u1", 0, 10), Ok(0));
        // Need 1 token = 1000 milli-tokens at 3/ms -> ceil(1000/3) = 334 ms
        assert_eq!(limiter.check("u1", 0, 1), Err(334));
        assert_eq!(limiter.check("u1", 333, 1), Err(1));
        assert_eq!(limiter.check("u1", 334, 1), Ok(0));

        // Long idle caps at capacity 10
        assert_eq!(limiter.check("u1", 1_000_000, 0), Ok(10));
    }
}
''',
        harness_self_check_solution=r'''
use std::collections::HashMap;

struct Bucket {
    milli_tokens: u128,
    last_ms: u64,
}

pub struct RateLimiter {
    capacity: u32,
    capacity_milli: u128,
    refill_per_sec: u128,
    clients: HashMap<String, Bucket>,
}

impl RateLimiter {
    pub fn new(capacity: u32, refill_per_sec: u32) -> Self {
        assert!(capacity > 0 && refill_per_sec > 0);
        Self {
            capacity,
            capacity_milli: u128::from(capacity) * 1000,
            refill_per_sec: u128::from(refill_per_sec),
            clients: HashMap::new(),
        }
    }

    pub fn check(&mut self, client_id: &str, now_ms: u64, cost: u32) -> Result<u32, u64> {
        let bucket = self.clients.entry(client_id.to_string()).or_insert(Bucket {
            milli_tokens: self.capacity_milli,
            last_ms: now_ms,
        });

        if now_ms > bucket.last_ms {
            let elapsed = u128::from(now_ms - bucket.last_ms);
            let added = elapsed * self.refill_per_sec;
            bucket.milli_tokens = (bucket.milli_tokens + added).min(self.capacity_milli);
            bucket.last_ms = now_ms;
        }

        if cost > self.capacity {
            return Err(u64::MAX);
        }

        let needed_milli = u128::from(cost) * 1000;
        if bucket.milli_tokens >= needed_milli {
            bucket.milli_tokens -= needed_milli;
            Ok((bucket.milli_tokens / 1000) as u32)
        } else {
            let deficit = needed_milli - bucket.milli_tokens;
            let wait_ms = (deficit + self.refill_per_sec - 1) / self.refill_per_sec;
            Err(wait_ms as u64)
        }
    }
}
''',
    ),
    EvalTask(
        task_id="rust_04_chunk_by_iter",
        track="rust",
        title="Lazy Generic ChunkBy Iterator Adapter",
        difficulty="medium",
        focus_area="generic iterators, trait bounds, lazy evaluation",
        prompt=(
            "Implement a lazy generic iterator adapter `ChunkBy` that groups consecutive elements while `predicate(&prev, &curr)` returns `true`.\n\n"
            "Required public API:\n"
            "```rust\n"
            "pub struct ChunkBy<I: Iterator, F> {\n"
            "    // fields\n"
            "}\n\n"
            "pub fn chunk_by<I, F>(iter: I, predicate: F) -> ChunkBy<I::IntoIter, F>\n"
            "where\n"
            "    I: IntoIterator,\n"
            "    F: FnMut(&I::Item, &I::Item) -> bool;\n\n"
            "impl<I, F> Iterator for ChunkBy<I, F>\n"
            "where\n"
            "    I: Iterator,\n"
            "    F: FnMut(&I::Item, &I::Item) -> bool,\n"
            "{\n"
            "    type Item = Vec<I::Item>;\n"
            "    fn next(&mut self) -> Option<Self::Item>;\n"
            "}\n"
            "```\n\n"
            "Behavior:\n"
            "- Empty input yields `None`.\n"
            "- Within a chunk `[x0, x1, ..., xk]`, `predicate(&x0, &x1)`, `predicate(&x1, &x2)`, ... all returned `true`.\n"
            "- As soon as `predicate(&xk, &next_item)` returns `false`, emit the current `Vec` and keep `next_item` as the first element of the next chunk.\n"
            "- Evaluation MUST be lazy (do not collect the entire underlying iterator upfront; it must work on infinite iterators with `.take(n)`).\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    fn groups_runs_and_handles_edges() {
        let empty: Vec<i32> = vec![];
        assert_eq!(chunk_by(empty, |a, b| a == b).collect::<Vec<_>>(), Vec::<Vec<i32>>::new());

        let single = vec![42];
        assert_eq!(chunk_by(single, |a, b| a == b).collect::<Vec<_>>(), vec![vec![42]]);

        // Strictly increasing runs
        let nums = vec![1, 2, 4, 2, 3, 1, 1];
        let chunks: Vec<Vec<i32>> = chunk_by(nums, |prev, curr| prev < curr).collect();
        assert_eq!(chunks, vec![vec![1, 2, 4], vec![2, 3], vec![1], vec![1]]);
    }

    #[test]
    fn works_lazily_on_infinite_iterators() {
        let infinite = 0u64..;
        // Group consecutive numbers sharing the same quotient mod/div 3: [0,1,2], [3,4,5], [6,7,8]
        let first_three: Vec<Vec<u64>> = chunk_by(infinite, |a, b| a / 3 == b / 3).take(3).collect();
        assert_eq!(first_three, vec![vec![0, 1, 2], vec![3, 4, 5], vec![6, 7, 8]]);
    }
}
''',
        harness_self_check_solution=r'''
pub struct ChunkBy<I: Iterator, F> {
    iter: I,
    predicate: F,
    buffered: Option<I::Item>,
}

pub fn chunk_by<I, F>(iter: I, predicate: F) -> ChunkBy<I::IntoIter, F>
where
    I: IntoIterator,
    F: FnMut(&I::Item, &I::Item) -> bool,
{
    ChunkBy {
        iter: iter.into_iter(),
        predicate,
        buffered: None,
    }
}

impl<I, F> Iterator for ChunkBy<I, F>
where
    I: Iterator,
    F: FnMut(&I::Item, &I::Item) -> bool,
{
    type Item = Vec<I::Item>;

    fn next(&mut self) -> Option<Self::Item> {
        let first = match self.buffered.take() {
            Some(item) => item,
            None => self.iter.next()?,
        };
        let mut group = vec![first];
        while let Some(candidate) = self.iter.next() {
            let last = group.last().expect("group is non-empty");
            if (self.predicate)(last, &candidate) {
                group.push(candidate);
            } else {
                self.buffered = Some(candidate);
                break;
            }
        }
        Some(group)
    }
}
''',
    ),
    EvalTask(
        task_id="rust_05_trie_autocomplete",
        track="rust",
        title="Weighted Prefix Autocomplete Trie",
        difficulty="medium",
        focus_area="trees, UTF-8 chars, custom sorting",
        prompt=(
            "Implement a weighted prefix `AutocompleteTrie` supporting insertion, score updates, removal, and top-k prefix suggestions.\n\n"
            "Required public API:\n"
            "```rust\n"
            "#[derive(Default)]\n"
            "pub struct AutocompleteTrie {\n"
            "    // fields\n"
            "}\n\n"
            "impl AutocompleteTrie {\n"
            "    pub fn new() -> Self;\n"
            "    /// Inserts `word` with `score`. If `word` already exists, overwrites its score with `score`.\n"
            "    pub fn insert(&mut self, word: &str, score: u32);\n"
            "    /// Removes `word` if present and returns `true`; returns `false` if `word` was not stored.\n"
            "    pub fn remove(&mut self, word: &str) -> bool;\n"
            "    /// Returns up to `k` stored `(word, score)` entries starting with `prefix` (including `prefix` itself if stored).\n"
            "    /// Sort by `score` DESCENDING, breaking ties by `word` ASCENDING (lexicographical).\n"
            "    /// Returns an empty `Vec` if `k == 0` or no words match.\n"
            "    pub fn suggest(&self, prefix: &str, k: usize) -> Vec<(String, u32)>;\n"
            "}\n"
            "```\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    fn insert_update_remove_and_rank_ties() {
        let mut trie = AutocompleteTrie::new();
        trie.insert("rust", 50);
        trie.insert("rustacean", 80);
        trie.insert("rustic", 80);
        trie.insert("ruby", 90);
        trie.insert("rustfmt", 60);

        // Tie between rustacean (80) and rustic (80) broken alphabetically
        assert_eq!(
            trie.suggest("rust", 3),
            vec![
                ("rustacean".to_string(), 80),
                ("rustic".to_string(), 80),
                ("rustfmt".to_string(), 60),
            ]
        );

        // Overwrite score of "rust" -> 100
        trie.insert("rust", 100);
        assert_eq!(
            trie.suggest("rust", 2),
            vec![
                ("rust".to_string(), 100),
                ("rustacean".to_string(), 80),
            ]
        );

        // Remove "rustacean", ensure children/siblings remain intact
        assert!(trie.remove("rustacean"));
        assert!(!trie.remove("rustacean"));
        assert!(!trie.remove("rus")); // prefix that wasn't a word

        assert_eq!(
            trie.suggest("rust", 5),
            vec![
                ("rust".to_string(), 100),
                ("rustic".to_string(), 80),
                ("rustfmt".to_string(), 60),
            ]
        );

        assert_eq!(trie.suggest("rust", 0), vec![]);
        assert_eq!(trie.suggest("python", 5), vec![]);
    }

    #[test]
    fn unicode_and_empty_prefix() {
        let mut trie = AutocompleteTrie::default();
        trie.insert("café", 10);
        trie.insert("camera", 10);
        assert_eq!(
            trie.suggest("", 10),
            vec![("café".to_string(), 10), ("camera".to_string(), 10)]
        );
    }
}
''',
        harness_self_check_solution=r'''
use std::collections::BTreeMap;

#[derive(Default)]
struct Node {
    score: Option<u32>,
    children: BTreeMap<char, Node>,
}

#[derive(Default)]
pub struct AutocompleteTrie {
    root: Node,
}

impl AutocompleteTrie {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn insert(&mut self, word: &str, score: u32) {
        let mut curr = &mut self.root;
        for ch in word.chars() {
            curr = curr.children.entry(ch).or_default();
        }
        curr.score = Some(score);
    }

    pub fn remove(&mut self, word: &str) -> bool {
        let mut curr = &mut self.root;
        for ch in word.chars() {
            let Some(next) = curr.children.get_mut(&ch) else {
                return false;
            };
            curr = next;
        }
        curr.score.take().is_some()
    }

    pub fn suggest(&self, prefix: &str, k: usize) -> Vec<(String, u32)> {
        if k == 0 {
            return Vec::new();
        }
        let mut curr = &self.root;
        for ch in prefix.chars() {
            let Some(next) = curr.children.get(&ch) else {
                return Vec::new();
            };
            curr = next;
        }
        let mut results = Vec::new();
        let mut buf = prefix.to_string();
        Self::collect(curr, &mut buf, &mut results);
        results.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
        results.truncate(k);
        results
    }

    fn collect(node: &Node, buf: &mut String, out: &mut Vec<(String, u32)>) {
        if let Some(score) = node.score {
            out.push((buf.clone(), score));
        }
        for (&ch, child) in &node.children {
            buf.push(ch);
            Self::collect(child, buf, out);
            buf.pop();
        }
    }
}
''',
    ),
    EvalTask(
        task_id="rust_06_interval_set",
        track="rust",
        title="Disjoint Half-Open Interval Set with Merge & Subtract",
        difficulty="hard",
        focus_area="invariant maintenance, interval splitting",
        prompt=(
            "Implement `IntervalSet` representing a normalized union of disjoint, sorted, non-empty half-open intervals `[start, end)` (`u64`).\n\n"
            "Required public API:\n"
            "```rust\n"
            "#[derive(Debug, Default, Clone, PartialEq, Eq)]\n"
            "pub struct IntervalSet {\n"
            "    // fields (must store normalized `Vec<(u64, u64)>` so `as_slice` returns `&[(u64, u64)]`)\n"
            "}\n\n"
            "impl IntervalSet {\n"
            "    pub fn new() -> Self;\n"
            "    /// Adds `[start, end)`. No-op if `start >= end`.\n"
            "    /// Automatically merges overlapping AND adjacent intervals (e.g. `[1, 3)` and `[3, 5)` merge into `[1, 5)`).\n"
            "    pub fn insert(&mut self, start: u64, end: u64);\n"
            "    /// Subtracts `[start, end)` from the set. No-op if `start >= end`.\n"
            "    /// May delete, trim, or split an existing interval into two disjoint intervals.\n"
            "    pub fn remove(&mut self, start: u64, end: u64);\n"
            "    /// Returns `true` iff `point` lies in some `[start, end)` (`start <= point < end`).\n"
            "    pub fn contains(&self, point: u64) -> bool;\n"
            "    /// Sum of `end - start` across all disjoint intervals.\n"
            "    pub fn total_len(&self) -> u64;\n"
            "    /// Normalized sorted disjoint intervals.\n"
            "    pub fn as_slice(&self) -> &[(u64, u64)];\n"
            "}\n"
            "```\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    fn merges_overlaps_and_adjacent_intervals() {
        let mut s = IntervalSet::new();
        s.insert(10, 10); // empty -> ignored
        s.insert(15, 5);  // invalid -> ignored
        assert_eq!(s.as_slice(), &[]);

        s.insert(10, 20);
        s.insert(1, 5);
        s.insert(5, 10); // adjacent to both [1,5) and [10,20) -> [1,20)
        assert_eq!(s.as_slice(), &[(1, 20)]);
        assert_eq!(s.total_len(), 19);
        assert!(!s.contains(0));
        assert!(s.contains(1));
        assert!(s.contains(19));
        assert!(!s.contains(20));
    }

    #[test]
    fn splits_trims_and_wipes_on_remove() {
        let mut s = IntervalSet::new();
        s.insert(0, 100);
        s.remove(20, 30); // split -> [0,20), [30,100)
        s.remove(50, 80); // split -> [0,20), [30,50), [80,100)
        assert_eq!(s.as_slice(), &[(0, 20), (30, 50), (80, 100)]);

        // Spanning removal across multiple intervals
        s.remove(15, 85);
        assert_eq!(s.as_slice(), &[(0, 15), (85, 100)]);
        assert_eq!(s.total_len(), 30);

        // Re-healing
        s.insert(15, 85);
        assert_eq!(s.as_slice(), &[(0, 100)]);
    }
}
''',
        harness_self_check_solution=r'''
#[derive(Debug, Default, Clone, PartialEq, Eq)]
pub struct IntervalSet {
    ranges: Vec<(u64, u64)>,
}

impl IntervalSet {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn insert(&mut self, mut start: u64, mut end: u64) {
        if start >= end {
            return;
        }
        let mut next = Vec::with_capacity(self.ranges.len() + 1);
        let mut inserted = false;
        for &(s, e) in &self.ranges {
            if e < start {
                next.push((s, e));
            } else if end < s {
                if !inserted {
                    next.push((start, end));
                    inserted = true;
                }
                next.push((s, e));
            } else {
                start = start.min(s);
                end = end.max(e);
            }
        }
        if !inserted {
            next.push((start, end));
        }
        self.ranges = next;
    }

    pub fn remove(&mut self, start: u64, end: u64) {
        if start >= end {
            return;
        }
        let mut next = Vec::with_capacity(self.ranges.len() + 1);
        for &(s, e) in &self.ranges {
            if e <= start || s >= end {
                next.push((s, e));
            } else {
                if s < start {
                    next.push((s, start));
                }
                if e > end {
                    next.push((end, e));
                }
            }
        }
        self.ranges = next;
    }

    pub fn contains(&self, point: u64) -> bool {
        self.ranges
            .binary_search_by(|&(s, e)| {
                if point < s {
                    std::cmp::Ordering::Greater
                } else if point >= e {
                    std::cmp::Ordering::Less
                } else {
                    std::cmp::Ordering::Equal
                }
            })
            .is_ok()
    }

    pub fn total_len(&self) -> u64 {
        self.ranges.iter().map(|&(s, e)| e - s).sum()
    }

    pub fn as_slice(&self) -> &[(u64, u64)] {
        &self.ranges
    }
}
''',
    ),
    EvalTask(
        task_id="rust_07_bounded_channel",
        track="rust",
        title="Thread-Safe Blocking Bounded Queue",
        difficulty="hard",
        focus_area="concurrency, Mutex, Condvar, graceful shutdown",
        prompt=(
            "Implement a thread-safe bounded FIFO queue `BoundedQueue<T>` using `std::sync::{Mutex, Condvar}`.\n\n"
            "Required public API:\n"
            "```rust\n"
            "#[derive(Debug, PartialEq, Eq)]\n"
            "pub enum SendError<T> {\n"
            "    Full(T),\n"
            "    Closed(T),\n"
            "}\n\n"
            "pub struct BoundedQueue<T> {\n"
            "    // fields\n"
            "}\n\n"
            "impl<T> BoundedQueue<T> {\n"
            "    /// Panics if `capacity == 0`.\n"
            "    pub fn new(capacity: usize) -> Self;\n"
            "    /// Non-blocking push: if closed returns `Err(SendError::Closed(item))`; if full returns `Err(SendError::Full(item))`.\n"
            "    pub fn try_push(&self, item: T) -> Result<(), SendError<T>>;\n"
            "    /// Blocking push: waits while full and open. If closed before or while waiting, returns `Err(SendError::Closed(item))`.\n"
            "    pub fn push(&self, item: T) -> Result<(), SendError<T>>;\n"
            "    /// Blocking pop: waits while empty and open. Continues draining buffered items after `close()`,\n"
            "    /// returning `None` ONLY when the queue is both closed AND empty.\n"
            "    pub fn pop(&self) -> Option<T>;\n"
            "    /// Marks the queue closed and wakes all blocked producers and consumers.\n"
            "    pub fn close(&self);\n"
            "}\n"
            "```\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;
    use std::sync::Arc;
    use std::thread;
    use std::time::Duration;

    #[test]
    fn non_blocking_and_drain_after_close() {
        let q = BoundedQueue::new(2);
        assert_eq!(q.try_push(10), Ok(()));
        assert_eq!(q.try_push(20), Ok(()));
        assert_eq!(q.try_push(30), Err(SendError::Full(30)));

        q.close();
        assert_eq!(q.try_push(40), Err(SendError::Closed(40)));
        assert_eq!(q.push(50), Err(SendError::Closed(50)));

        // Buffered items still drain in FIFO order
        assert_eq!(q.pop(), Some(10));
        assert_eq!(q.pop(), Some(20));
        assert_eq!(q.pop(), None);
    }

    #[test]
    fn multi_producer_multi_consumer_and_close_wakeup() {
        let q = Arc::new(BoundedQueue::new(3));
        let mut producers = Vec::new();
        for p in 0..4u32 {
            let qc = Arc::clone(&q);
            producers.push(thread::spawn(move || {
                for i in 0..25u32 {
                    qc.push(p * 100 + i).unwrap();
                }
            }));
        }

        let mut consumers = Vec::new();
        for _ in 0..2 {
            let qc = Arc::clone(&q);
            consumers.push(thread::spawn(move || {
                let mut local = Vec::new();
                while let Some(v) = qc.pop() {
                    local.push(v);
                }
                local
            }));
        }

        for h in producers {
            h.join().unwrap();
        }
        q.close();

        let mut collected = Vec::new();
        for c in consumers {
            collected.extend(c.join().unwrap());
        }
        collected.sort_unstable();
        assert_eq!(collected.len(), 100);

        // Verify blocked push wakes up with Closed when queue is full and closed
        let q2 = Arc::new(BoundedQueue::new(1));
        q2.push(1).unwrap();
        let q2_clone = Arc::clone(&q2);
        let blocked_sender = thread::spawn(move || q2_clone.push(2));
        thread::sleep(Duration::from_millis(30));
        q2.close();
        assert_eq!(blocked_sender.join().unwrap(), Err(SendError::Closed(2)));
    }
}
''',
        harness_self_check_solution=r'''
use std::collections::VecDeque;
use std::sync::{Condvar, Mutex};

#[derive(Debug, PartialEq, Eq)]
pub enum SendError<T> {
    Full(T),
    Closed(T),
}

struct State<T> {
    buf: VecDeque<T>,
    closed: bool,
}

pub struct BoundedQueue<T> {
    capacity: usize,
    state: Mutex<State<T>>,
    not_empty: Condvar,
    not_full: Condvar,
}

impl<T> BoundedQueue<T> {
    pub fn new(capacity: usize) -> Self {
        assert!(capacity > 0, "capacity must be > 0");
        Self {
            capacity,
            state: Mutex::new(State {
                buf: VecDeque::with_capacity(capacity),
                closed: false,
            }),
            not_empty: Condvar::new(),
            not_full: Condvar::new(),
        }
    }

    pub fn try_push(&self, item: T) -> Result<(), SendError<T>> {
        let mut guard = self.state.lock().unwrap();
        if guard.closed {
            return Err(SendError::Closed(item));
        }
        if guard.buf.len() >= self.capacity {
            return Err(SendError::Full(item));
        }
        guard.buf.push_back(item);
        self.not_empty.notify_one();
        Ok(())
    }

    pub fn push(&self, item: T) -> Result<(), SendError<T>> {
        let mut guard = self.state.lock().unwrap();
        while !guard.closed && guard.buf.len() >= self.capacity {
            guard = self.not_full.wait(guard).unwrap();
        }
        if guard.closed {
            return Err(SendError::Closed(item));
        }
        guard.buf.push_back(item);
        self.not_empty.notify_one();
        Ok(())
    }

    pub fn pop(&self) -> Option<T> {
        let mut guard = self.state.lock().unwrap();
        while guard.buf.is_empty() && !guard.closed {
            guard = self.not_empty.wait(guard).unwrap();
        }
        let item = guard.buf.pop_front();
        if item.is_some() {
            self.not_full.notify_one();
        }
        item
    }

    pub fn close(&self) {
        let mut guard = self.state.lock().unwrap();
        guard.closed = true;
        self.not_empty.notify_all();
        self.not_full.notify_all();
    }
}
''',
    ),
    EvalTask(
        task_id="rust_08_checked_expr_eval",
        track="rust",
        title="Checked Recursive-Descent Arithmetic Evaluator",
        difficulty="hard",
        focus_area="recursive descent parsing, checked i64 overflow",
        prompt=(
            "Implement an arithmetic expression evaluator `eval_expr` over `i64` with operator precedence, parentheses, unary `+/-`, and checked overflow.\n\n"
            "Required public API:\n"
            "```rust\n"
            "#[derive(Debug, PartialEq, Eq)]\n"
            "pub enum EvalError {\n"
            "    SyntaxError,\n"
            "    DivisionByZero,\n"
            "    Overflow,\n"
            "}\n\n"
            "pub fn eval_expr(expr: &str) -> Result<i64, EvalError>;\n"
            "```\n\n"
            "Rules:\n"
            "1. Supported syntax:\n"
            "   - Base-10 integer literals (`0`..`9`), arbitrary ASCII whitespace\n"
            "   - Parentheses `(` `)`\n"
            "   - Unary prefix `+` and `-` (binds tighter than `*` and `/`; may chain, e.g., `--5`, `3 * -2`, `-(1 + 2)`)\n"
            "   - Multiplicative `*` and `/` (left-associative; `/` truncates toward zero)\n"
            "   - Additive `+` and `-` (left-associative)\n"
            "2. Error handling:\n"
            "   - Empty expressions, unknown characters, missing operands, or unmatched parentheses -> `Err(EvalError::SyntaxError)`.\n"
            "   - Division by `0` -> `Err(EvalError::DivisionByZero)`.\n"
            "   - Any literal or intermediate operation exceeding `i64::MIN..=i64::MAX` (including `i64::MIN / -1` and `-i64::MIN`, while allowing `-9223372036854775808`!) -> `Err(EvalError::Overflow)`.\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    fn precedence_associativity_and_unary_chains() {
        assert_eq!(eval_expr(" 2 + 3 * 4 "), Ok(14));
        assert_eq!(eval_expr("(2 + 3) * 4"), Ok(20));
        assert_eq!(eval_expr("20 - 5 - 3"), Ok(12));
        assert_eq!(eval_expr("100 / 3 / 3"), Ok(11));
        assert_eq!(eval_expr("--5 + -3 * -(2 + 1)"), Ok(14));
        assert_eq!(eval_expr("+42"), Ok(42));
        assert_eq!(eval_expr("-7 / 2"), Ok(-3));
    }

    #[test]
    fn checked_overflow_and_i64_min_literal() {
        assert_eq!(eval_expr("-9223372036854775808"), Ok(i64::MIN));
        assert_eq!(eval_expr("9223372036854775808"), Err(EvalError::Overflow));
        assert_eq!(eval_expr("-(-9223372036854775808)"), Err(EvalError::Overflow));
        assert_eq!(eval_expr("-9223372036854775808 / -1"), Err(EvalError::Overflow));
        assert_eq!(eval_expr("9223372036854775807 + 1"), Err(EvalError::Overflow));
        assert_eq!(eval_expr("5000000000 * 5000000000"), Err(EvalError::Overflow));
    }

    #[test]
    fn division_by_zero_and_syntax_errors() {
        assert_eq!(eval_expr("10 / (5 - 5)"), Err(EvalError::DivisionByZero));
        assert_eq!(eval_expr(""), Err(EvalError::SyntaxError));
        assert_eq!(eval_expr("   "), Err(EvalError::SyntaxError));
        assert_eq!(eval_expr("1 + * 2"), Err(EvalError::SyntaxError));
        assert_eq!(eval_expr("(1 + 2"), Err(EvalError::SyntaxError));
        assert_eq!(eval_expr("1 + 2)"), Err(EvalError::SyntaxError));
        assert_eq!(eval_expr("()"), Err(EvalError::SyntaxError));
        assert_eq!(eval_expr("12 34"), Err(EvalError::SyntaxError));
    }
}
''',
        harness_self_check_solution=r'''
#[derive(Debug, PartialEq, Eq)]
pub enum EvalError {
    SyntaxError,
    DivisionByZero,
    Overflow,
}

struct Parser<'a> {
    bytes: &'a [u8],
    pos: usize,
}

impl<'a> Parser<'a> {
    fn new(input: &'a str) -> Self {
        Self {
            bytes: input.as_bytes(),
            pos: 0,
        }
    }

    fn skip_ws(&mut self) {
        while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
            self.pos += 1;
        }
    }

    fn peek(&mut self) -> Option<u8> {
        self.skip_ws();
        self.bytes.get(self.pos).copied()
    }

    fn parse_expr(&mut self) -> Result<i64, EvalError> {
        let mut lhs = self.parse_term()?;
        while let Some(op) = self.peek() {
            if op == b'+' || op == b'-' {
                self.pos += 1;
                let rhs = self.parse_term()?;
                lhs = if op == b'+' {
                    lhs.checked_add(rhs).ok_or(EvalError::Overflow)?
                } else {
                    lhs.checked_sub(rhs).ok_or(EvalError::Overflow)?
                };
            } else {
                break;
            }
        }
        Ok(lhs)
    }

    fn parse_term(&mut self) -> Result<i64, EvalError> {
        let mut lhs = self.parse_unary(false)?;
        while let Some(op) = self.peek() {
            if op == b'*' || op == b'/' {
                self.pos += 1;
                let rhs = self.parse_unary(false)?;
                lhs = if op == b'*' {
                    lhs.checked_mul(rhs).ok_or(EvalError::Overflow)?
                } else {
                    if rhs == 0 {
                        return Err(EvalError::DivisionByZero);
                    }
                    lhs.checked_div(rhs).ok_or(EvalError::Overflow)?
                };
            } else {
                break;
            }
        }
        Ok(lhs)
    }

    fn parse_unary(&mut self, negate: bool) -> Result<i64, EvalError> {
        match self.peek() {
            Some(b'+') => {
                self.pos += 1;
                let val = self.parse_unary(false)?;
                if negate {
                    val.checked_neg().ok_or(EvalError::Overflow)
                } else {
                    Ok(val)
                }
            }
            Some(b'-') => {
                self.pos += 1;
                if negate {
                    let inner = self.parse_unary(true)?;
                    inner.checked_neg().ok_or(EvalError::Overflow)
                } else {
                    self.parse_unary(true)
                }
            }
            _ => self.parse_primary(negate),
        }
    }

    fn parse_primary(&mut self, negate: bool) -> Result<i64, EvalError> {
        match self.peek() {
            Some(b'(') => {
                self.pos += 1;
                let val = self.parse_expr()?;
                if self.peek() != Some(b')') {
                    return Err(EvalError::SyntaxError);
                }
                self.pos += 1;
                if negate {
                    val.checked_neg().ok_or(EvalError::Overflow)
                } else {
                    Ok(val)
                }
            }
            Some(ch) if ch.is_ascii_digit() => self.parse_number(negate),
            _ => Err(EvalError::SyntaxError),
        }
    }

    fn parse_number(&mut self, negate: bool) -> Result<i64, EvalError> {
        self.skip_ws();
        let start = self.pos;
        let mut acc: i64 = 0;
        while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_digit() {
            let digit = i64::from(self.bytes[self.pos] - b'0');
            acc = acc.checked_mul(10).ok_or(EvalError::Overflow)?;
            acc = if negate {
                acc.checked_sub(digit).ok_or(EvalError::Overflow)?
            } else {
                acc.checked_add(digit).ok_or(EvalError::Overflow)?
            };
            self.pos += 1;
        }
        if self.pos == start {
            return Err(EvalError::SyntaxError);
        }
        Ok(acc)
    }
}

pub fn eval_expr(expr: &str) -> Result<i64, EvalError> {
    let mut parser = Parser::new(expr);
    let result = parser.parse_expr()?;
    if parser.peek().is_some() {
        return Err(EvalError::SyntaxError);
    }
    Ok(result)
}
''',
    ),
    EvalTask(
        task_id="rust_09_cow_template",
        track="rust",
        title="Zero-Allocation Cow<'a, str> Template Renderer",
        difficulty="medium",
        focus_area="Cow<'a, str>, lifetimes, string scanning",
        prompt=(
            "Implement `render_template` that renders `{{ key }}` placeholders from a variable map and returns `Cow::Borrowed(template)` when no substitution occurs.\n\n"
            "Required public API:\n"
            "```rust\n"
            "use std::borrow::Cow;\n"
            "use std::collections::HashMap;\n\n"
            "#[derive(Debug, PartialEq, Eq)]\n"
            "pub enum TemplateError {\n"
            "    UnclosedPlaceholder,\n"
            "    UnmatchedClosingBrace,\n"
            "    EmptyPlaceholder,\n"
            "    MissingVariable(String),\n"
            "}\n\n"
            "pub fn render_template<'a>(\n"
            "    template: &'a str,\n"
            "    vars: &HashMap<&str, &str>,\n"
            ") -> Result<Cow<'a, str>, TemplateError>;\n"
            "```\n\n"
            "Rules:\n"
            "1. `{{` opens a placeholder and scans until the next `}}`. If `}}` is missing, return `Err(TemplateError::UnclosedPlaceholder)`.\n"
            "2. Any `}}` encountered outside an open placeholder returns `Err(TemplateError::UnmatchedClosingBrace)`. Single `{` or `}` literals are allowed as normal text.\n"
            "3. Trim ASCII whitespace around the variable name inside `{{ ... }}`. If the trimmed name is empty, return `Err(TemplateError::EmptyPlaceholder)`.\n"
            "4. Look up the trimmed name in `vars`. If absent, return `Err(TemplateError::MissingVariable(name.to_string()))`.\n"
            "5. If `template` is valid and contains NO `{{ ... }}` placeholders, you MUST return `Ok(Cow::Borrowed(template))` without allocating.\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;
    use std::borrow::Cow;
    use std::collections::HashMap;

    #[test]
    fn zero_allocation_when_no_placeholders() {
        let vars = HashMap::new();
        let text = String::from("Plain text with {single} braces only!");
        let rendered = render_template(&text, &vars).unwrap();
        assert!(matches!(rendered, Cow::Borrowed(_)), "must return Cow::Borrowed when no placeholders exist");
        assert_eq!(rendered, "Plain text with {single} braces only!");
    }

    #[test]
    fn renders_placeholders_and_handles_all_errors() {
        let mut vars = HashMap::new();
        vars.insert("name", "Piyush");
        vars.insert("model", "qwen3.5:4b");

        let out = render_template("Hello {{ name }}, running {{model}}!", &vars).unwrap();
        assert_eq!(out, "Hello Piyush, running qwen3.5:4b!");

        assert_eq!(
            render_template("Hello {{ name ", &vars),
            Err(TemplateError::UnclosedPlaceholder)
        );
        assert_eq!(
            render_template("Oops }} here", &vars),
            Err(TemplateError::UnmatchedClosingBrace)
        );
        assert_eq!(
            render_template("Empty {{   }} key", &vars),
            Err(TemplateError::EmptyPlaceholder)
        );
        assert_eq!(
            render_template("Missing {{ gpu }}", &vars),
            Err(TemplateError::MissingVariable("gpu".to_string()))
        );
    }
}
''',
        harness_self_check_solution=r'''
use std::borrow::Cow;
use std::collections::HashMap;

#[derive(Debug, PartialEq, Eq)]
pub enum TemplateError {
    UnclosedPlaceholder,
    UnmatchedClosingBrace,
    EmptyPlaceholder,
    MissingVariable(String),
}

pub fn render_template<'a>(
    template: &'a str,
    vars: &HashMap<&str, &str>,
) -> Result<Cow<'a, str>, TemplateError> {
    if !template.contains("{{") && !template.contains("}}") {
        return Ok(Cow::Borrowed(template));
    }

    let mut out = String::with_capacity(template.len());
    let mut rest = template;
    let mut had_placeholder = false;

    while !rest.is_empty() {
        let next_open = rest.find("{{");
        let next_close = rest.find("}}");

        match (next_open, next_close) {
            (None, None) => {
                out.push_str(rest);
                break;
            }
            (None, Some(_)) => return Err(TemplateError::UnmatchedClosingBrace),
            (Some(o), Some(c)) if c < o => return Err(TemplateError::UnmatchedClosingBrace),
            (Some(o), _) => {
                had_placeholder = true;
                out.push_str(&rest[..o]);
                let after_open = &rest[o + 2..];
                let Some(end_rel) = after_open.find("}}") else {
                    return Err(TemplateError::UnclosedPlaceholder);
                };
                let key = after_open[..end_rel].trim_ascii();
                if key.is_empty() {
                    return Err(TemplateError::EmptyPlaceholder);
                }
                let Some(&val) = vars.get(key) else {
                    return Err(TemplateError::MissingVariable(key.to_string()));
                };
                out.push_str(val);
                rest = &after_open[end_rel + 2..];
            }
        }
    }

    if !had_placeholder {
        Ok(Cow::Borrowed(template))
    } else {
        Ok(Cow::Owned(out))
    }
}
''',
    ),
    EvalTask(
        task_id="rust_10_dag_wave_scheduler",
        track="rust",
        title="Parallel DAG Execution Wave Scheduler",
        difficulty="hard",
        focus_area="graph algorithms, cycle detection, duplicate-edge deduplication",
        prompt=(
            "Implement `schedule_waves` to group `0..num_nodes` tasks into parallel topological execution waves.\n\n"
            "Required public API:\n"
            "```rust\n"
            "#[derive(Debug, PartialEq, Eq)]\n"
            "pub enum DagError {\n"
            "    NodeOutOfRange(usize),\n"
            "    CycleDetected,\n"
            "}\n\n"
            "/// Each `(dep, target)` pair means `dep` must finish in an earlier wave than `target`.\n"
            "pub fn schedule_waves(\n"
            "    num_nodes: usize,\n"
            "    dependencies: &[(usize, usize)],\n"
            ") -> Result<Vec<Vec<usize>>, DagError>;\n"
            "```\n\n"
            "Rules:\n"
            "1. Validate bounds FIRST across all `(dep, target)` pairs in order: if any node index `>= num_nodes`, return `Err(DagError::NodeOutOfRange(bad_index))`.\n"
            "2. If `num_nodes == 0` (and `dependencies` is empty), return `Ok(vec![])`.\n"
            "3. Duplicate `(dep, target)` pairs in `dependencies` MUST be deduplicated so in-degrees are not overcounted.\n"
            "4. Self-loops `(u, u)` or multi-node cycles must return `Err(DagError::CycleDetected)`.\n"
            "5. Wave 0 contains all nodes with 0 dependencies, sorted in ascending order. Each subsequent wave contains all remaining nodes whose dependencies all completed in earlier waves, sorted in ascending order.\n\n"
            + COMMON_RUST_RULES
        ),
        hidden_tests=r'''
#[cfg(test)]
mod __hidden_eval_tests {
    use super::*;

    #[test]
    fn schedules_parallel_waves_with_duplicate_edges() {
        // 0 -> 2, 1 -> 2, 1 -> 3, 2 -> 4, 3 -> 4 (with duplicate edges!)
        let deps = vec![(0, 2), (1, 2), (0, 2), (1, 3), (2, 4), (3, 4), (3, 4)];
        let waves = schedule_waves(5, &deps).unwrap();
        assert_eq!(waves, vec![vec![0, 1], vec![2, 3], vec![4]]);

        // Disconnected nodes all appear in wave 0 sorted
        assert_eq!(schedule_waves(3, &[]), Ok(vec![vec![0, 1, 2]]));
        assert_eq!(schedule_waves(0, &[]), Ok(vec![]));
    }

    #[test]
    fn detects_out_of_range_and_cycles() {
        assert_eq!(schedule_waves(0, &[(0, 0)]), Err(DagError::NodeOutOfRange(0)));
        assert_eq!(schedule_waves(3, &[(0, 1), (1, 5)]), Err(DagError::NodeOutOfRange(5)));
        // Bounds checked before cycle check
        assert_eq!(schedule_waves(2, &[(0, 1), (1, 0), (0, 9)]), Err(DagError::NodeOutOfRange(9)));

        // Self-loop and 3-cycle
        assert_eq!(schedule_waves(2, &[(1, 1)]), Err(DagError::CycleDetected));
        assert_eq!(
            schedule_waves(4, &[(0, 1), (1, 2), (2, 1), (2, 3)]),
            Err(DagError::CycleDetected)
        );
    }
}
''',
        harness_self_check_solution=r'''
use std::collections::BTreeSet;

#[derive(Debug, PartialEq, Eq)]
pub enum DagError {
    NodeOutOfRange(usize),
    CycleDetected,
}

pub fn schedule_waves(
    num_nodes: usize,
    dependencies: &[(usize, usize)],
) -> Result<Vec<Vec<usize>>, DagError> {
    for &(dep, target) in dependencies {
        if dep >= num_nodes {
            return Err(DagError::NodeOutOfRange(dep));
        }
        if target >= num_nodes {
            return Err(DagError::NodeOutOfRange(target));
        }
    }
    if num_nodes == 0 {
        return Ok(Vec::new());
    }

    let mut adj: Vec<BTreeSet<usize>> = vec![BTreeSet::new(); num_nodes];
    let mut indegree = vec![0usize; num_nodes];

    for &(dep, target) in dependencies {
        if dep == target {
            return Err(DagError::CycleDetected);
        }
        if adj[dep].insert(target) {
            indegree[target] += 1;
        }
    }

    let mut current_wave: Vec<usize> = (0..num_nodes).filter(|&u| indegree[u] == 0).collect();
    let mut waves = Vec::new();
    let mut scheduled = 0usize;

    while !current_wave.is_empty() {
        scheduled += current_wave.len();
        let mut next_wave = Vec::new();
        for &u in &current_wave {
            for &v in &adj[u] {
                indegree[v] -= 1;
                if indegree[v] == 0 {
                    next_wave.push(v);
                }
            }
        }
        next_wave.sort_unstable();
        waves.push(current_wave);
        current_wave = next_wave;
    }

    if scheduled != num_nodes {
        return Err(DagError::CycleDetected);
    }
    Ok(waves)
}
''',
    ),
]
