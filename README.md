# Qwen 3.5 (4B) — Rust & React Native Hidden-Test Evaluation Suite

Strict evaluation harness for benchmarking base `qwen3.5:4b` vs. fine-tuned LoRA GGUF specialists locally on 4 GB VRAM hardware.

## Hard Rules
1. **Strict Train/Eval Separation (`DO_NOT_TRAIN`):** Nothing inside this benchmark directory (prompts, hidden tests, or harness self-check solutions) may ever be placed into training datasets.
2. **No Synthetic Frontier Data:** Future LoRA datasets must come solely from permissively licensed human repositories / exercises verified by real compilers and test runners—never Gemini or Claude outputs.
3. **Real Compiler & Runtime Verification Only:**
   - **Rust (10 tasks):** Compiled and tested with `cargo test --lib` (Rust 2021, zero external crates).
   - **React Native (10 tasks):** Checked with strict TypeScript (`tsc --noEmit --strict`) and executed with Jest + `@testing-library/react-native`.

## Usage

```powershell
# 1. Self-verify all 20 hidden test suites
python runner\verify_harness.py

# 2. Run baseline evaluation on qwen3.5:4b
python runner\evaluate.py --model qwen3.5:4b --tag baseline
```
