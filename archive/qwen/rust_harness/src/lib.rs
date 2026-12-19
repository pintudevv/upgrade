#[derive(Debug, PartialEq, Eq)]
pub enum DagError {
    NodeOutOfRange(usize),
    CycleDetected,
}

/// Each `(dep, target)` pair means `dep` must finish in an earlier wave than `target`.
pub fn schedule_waves(
    num_nodes: usize,
    dependencies: &[(usize, usize)],
) -> Result<Vec<Vec<usize>>, DagError> {
    // Rule 1: Validate bounds FIRST across all pairs
    for &(dep, target) in dependencies {
        if dep >= num_nodes {
            return Err(DagError::NodeOutOfRange(dep));
        }
        if target >= num_nodes {
            return Err(DagError::NodeOutOfRange(target));
        }
    }

    // Rule 2: Handle empty case
    if num_nodes == 0 {
        return Ok(vec![]);
    }

    // Rule 3: Deduplicate dependencies to avoid overcounting in-degrees
    let mut unique_deps: std::collections::HashSet<(usize, usize)> = std::collections::HashSet::new();
    for &(dep, target) in dependencies {
        unique_deps.insert((dep, target));
    }

    // Build adjacency list and in-degree count
    let mut adj: Vec<Vec<usize>> = vec![vec![]; num_nodes];
    let mut in_degree: Vec<usize> = vec![0; num_nodes];

    for &(dep, target) in &unique_deps {
        adj[dep].push(target);
        in_degree[target] += 1;
    }

    // Rule 4: Detect self-loops and cycles
    // A self-loop (u, u) will cause in_degree[u] to be at least 1 initially.
    // However, we need to be careful: if we have (u, u), u depends on itself.
    // In a valid DAG, no node can depend on itself.
    // If in_degree[u] > 0 initially, it means u has a dependency.
    // If that dependency is u itself, it's a cycle.
    // But wait, if we have (u, v) and (v, u), that's also a cycle.
    // Standard topological sort detects cycles if we can't process all nodes.
    // However, we must detect cycles early or ensure the algorithm handles them.
    // Let's use Kahn's algorithm. If we process all nodes, no cycle.
    // If we don't process all nodes, there is a cycle.
    // BUT: Rule 4 says "Self-loops (u, u) or multi-node cycles must return Err".
    // So we can run Kahn's and if the result has fewer nodes than num_nodes, it's a cycle.
    // However, we must also specifically detect self-loops if they exist?
    // Actually, a self-loop (u, u) means u depends on u. In Kahn's:
    // in_degree[u] starts at 1 (from u->u).
    // Queue starts with nodes having in_degree 0. u is not in queue.
    // We process other nodes. u never gets added to queue.
    // So at the end, count < num_nodes.
    // This covers self-loops and multi-node cycles.
    
    // Let's double check: what if there is a cycle but no self-loop?
    // e.g., 0->1, 1->0.
    // in_degree[0]=1, in_degree[1]=1.
    // Queue is empty. Process 0 nodes. Count=0 < 2. Cycle detected.
    
    // What if there is a self-loop?
    // e.g., 0->0.
    // in_degree[0]=1.
    // Queue empty. Process 0 nodes. Count=0 < 1. Cycle detected.
    
    // So Kahn's algorithm naturally detects cycles.
    
    let mut queue: Vec<usize> = in_degree
        .iter()
        .enumerate()
        .filter(|&(_, &deg)| deg == 0)
        .map(|(i, _)| i)
        .collect();
    
    queue.sort(); // Sort for deterministic order in wave 0
    
    let mut waves: Vec<Vec<usize>> = Vec::new();
    let mut processed_count = 0;
    
    while let Some(node) = queue.pop() {
        processed_count += 1;
        waves.push(vec![node]);
        
        // We need to process neighbors. But wait, the queue above was just for wave 0.
        // We need to maintain the queue across waves.
        // Let's restart the queue logic properly.
    }
    
    // Re-implement Kahn's properly
    let mut queue: Vec<usize> = in_degree
        .iter()
        .enumerate()
        .filter(|&(_, &deg)| deg == 0)
        .map(|(i, _)| i)
        .collect();
    queue.sort();
    
    let mut processed_count = 0;
    let mut current_wave: Vec<usize> = Vec::new();
    
    while !queue.is_empty() {
        // All nodes in queue are ready for the current wave
        // We need to collect them, process them, then add their neighbors to the next wave
        // But wait, the queue contains nodes ready NOW.
        // We should process all nodes in the queue as the current wave.
        
        // Actually, let's just use a while loop that processes one node at a time?
        // No, Kahn's processes one node, reduces neighbors, adds new ready nodes.
        // The order of processing within a wave doesn't matter for correctness of waves,
        // but the problem says "sorted in ascending order".
        // So we should collect all nodes that become ready (in_degree becomes 0) at the same time,
        // and they should be sorted.
        
        // Let's restructure:
        // 1. Identify all nodes with in_degree 0. These form Wave 0.
        // 2. For each node in Wave 0, decrement in_degree of neighbors.
        // 3. If a neighbor's in_degree becomes 0, add it to a list of "ready for next wave".
        // 4. Sort the "ready for next wave" list.
        // 5. Repeat until no nodes left.
        
        // But wait, if we have 0->1, 0->2.
        // Wave 0: [0].
        // Process 0: neighbors 1, 2. in_degree[1] becomes 0, in_degree[2] becomes 0.
        // Ready for next wave: [1, 2].
        // Wave 1: [1, 2].
        // Correct.
        
        // What if 0->1, 1->2.
        // Wave 0: [0].
        // Process 0: neighbor 1. in_degree[1] becomes 0.
        // Ready: [1].
        // Wave 1: [1].
        // Process 1: neighbor 2. in_degree[2] becomes 0.
        // Ready: [2].
        // Wave 2: [2].
        // Correct.
        
        // What if 0->1, 2->1.
        // Wave 0: [0, 2].
        // Process 0: neighbor 1. in_degree[1] becomes 1 (was 2).
        // Process 2: neighbor 1. in_degree[1] becomes 0.
        // Ready: [1].
        // Wave 1: [1].
        // Correct.
        
        // So the algorithm:
        // 1. Find all nodes with in_degree 0. Sort them. This is Wave 0.
        // 2. For each node in Wave 0, iterate its neighbors. Decrement in_degree.
        //    If in_degree becomes 0, add to a temporary list.
        // 3. Sort the temporary list. This is Wave 1.
        // 4. Repeat until no nodes left.
        
        // Wait, step 2: we must process ALL nodes in the current wave before moving to the next.
        // Because if we process one node and add a neighbor to the "ready" list,
        // that neighbor should only be added when ALL its dependencies are done.
        // In the example 0->1, 2->1.
        // Wave 0: [0, 2].
        // If we process 0 first: in_degree[1] becomes 1. Not 0.
        // Then process 2: in_degree[1] becomes 0. Add 1 to ready.
        // So 1 is added after both 0 and 2 are processed. Correct.
        
        // What if 0->1, 0->2.
        // Wave 0: [0].
        // Process 0: in_degree[1] becomes 0, in_degree[2] becomes 0.
        // Ready: [1, 2].
        // Correct.
        
        // So the logic is:
        // current_wave = sorted nodes with in_degree 0
        // next_wave_candidates = []
        // for node in current_wave:
        //    for neighbor in adj[node]:
        //        in_degree[neighbor] -= 1
        //        if in_degree[neighbor] == 0:
        //            next_wave_candidates.push(neighbor)
        // next_wave = sorted(next_wave_candidates)
        // waves.push(next_wave)
        // current_wave = next_wave
        
        // But wait, what if a node has no dependencies? It starts in Wave 0.
        // What if num_nodes > 0 but no edges?
        // Wave 0: all nodes.
        // Correct.
        
        // Let's implement this.
        
        // But wait, we need to handle the case where we have a cycle.
        // If we finish the loop and processed_count < num_nodes, then cycle.
        
        // Let's restart the queue logic properly.
        
        // Reset in_degree for clarity? No, we already built it.
        
        // Let's use a different approach:
        // Use a queue for Kahn's, but collect all nodes that become ready at the same "level".
        // Actually, the standard Kahn's algorithm processes one node at a time.
        // We can modify it to collect all nodes that become ready in the same iteration.
        
        // Let's do it iteratively:
        
        let mut queue: Vec<usize> = in_degree
            .iter()
            .enumerate()
            .filter(|&(_, &deg)| deg == 0)
            .map(|(i, _)| i)
            .collect();
        queue.sort();
        
        let mut processed_count = 0;
        
        while !queue.is_empty() {
            let current_wave_size = queue.len();
            let mut next_wave: Vec<usize> = Vec::new();
            
            // Process all nodes in the current wave
            for _ in 0..current_wave_size {
                if queue.is_empty() {
                    break;
                }
                let node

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

