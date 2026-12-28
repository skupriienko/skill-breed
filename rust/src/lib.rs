#![forbid(unsafe_code)]

use std::collections::HashMap;

pub const MAX_SKILL_FILE_BYTES: usize = 512_000;

const SENSOR_PREFIXES: &[&str] = &[
    "detect", "audit", "scan", "search", "inspect", "read", "parse", "measure", "monitor",
];
const COGNITION_PREFIXES: &[&str] = &[
    "reason", "decide", "plan", "classify", "evaluate", "optimize", "prioritize", "synthesize",
];
const ACTUATOR_PREFIXES: &[&str] = &[
    "write", "modify", "execute", "format", "lint", "generate", "patch", "deploy", "emit",
];
const INVARIANT_PREFIXES: &[&str] = &[
    "invariant", "ceiling", "must", "never", "strictly", "contract", "bound", "budget",
];

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct LexemeSummary {
    pub sensor: Option<String>,
    pub cognition: Option<String>,
    pub actuator: Option<String>,
    pub invariant: Option<String>,
}

pub fn xorshift64star(mut state: u64) -> u64 {
    if state == 0 {
        state = 0x9E37_79B9_7F4A_7C15;
    }
    state ^= state >> 12;
    state ^= state << 25;
    state ^= state >> 27;
    state.wrapping_mul(0x2545_F491_4F6C_DD1D)
}

pub fn seeded_indices(len: usize, seed: u64) -> Vec<usize> {
    let mut idx: Vec<usize> = (0..len).collect();
    let mut state = if seed == 0 { 0x9E37_79B9_7F4A_7C15 } else { seed };
    for i in (1..len).rev() {
        state = xorshift64star(state);
        let j = (state as usize) % (i + 1);
        idx.swap(i, j);
    }
    idx
}

pub fn batch_heterosis_score(
    score_a: f64,
    score_b: f64,
    hybrid_score: f64,
    same_genus: bool,
    min_threshold: f64,
) -> (f64, bool) {
    let base_max = if score_a.max(score_b) > 0.0 {
        score_a.max(score_b)
    } else {
        1.0
    };
    let bonus = if same_genus { 1.08 } else { 1.25 };
    let ratio = (hybrid_score * bonus) / base_max;
    (ratio, ratio >= min_threshold)
}

fn best_token(counts: &HashMap<String, usize>) -> Option<String> {
    counts
        .iter()
        .max_by(|(k1, v1), (k2, v2)| v1.cmp(v2).then_with(|| k1.cmp(k2)))
        .map(|(k, _)| k.clone())
}

pub fn extract_lexemes(text: &str) -> LexemeSummary {
    let bounded = if text.len() > MAX_SKILL_FILE_BYTES {
        let mut end = MAX_SKILL_FILE_BYTES;
        while end > 0 && !text.is_char_boundary(end) {
            end -= 1;
        }
        &text[..end]
    } else {
        text
    };

    let mut sensors: HashMap<String, usize> = HashMap::new();
    let mut cognition: HashMap<String, usize> = HashMap::new();
    let mut actuators: HashMap<String, usize> = HashMap::new();
    let mut invariants: HashMap<String, usize> = HashMap::new();

    for raw_tok in bounded.split(|c: char| !(c.is_ascii_alphanumeric() || c == '_')) {
        if raw_tok.is_empty() {
            continue;
        }
        let lower = raw_tok.to_ascii_lowercase();
        if SENSOR_PREFIXES.iter().any(|p| lower.starts_with(p)) {
            *sensors.entry(lower.clone()).or_insert(0) += 1;
        }
        if COGNITION_PREFIXES.iter().any(|p| lower.starts_with(p)) {
            *cognition.entry(lower.clone()).or_insert(0) += 1;
        }
        if ACTUATOR_PREFIXES.iter().any(|p| lower.starts_with(p)) {
            *actuators.entry(lower.clone()).or_insert(0) += 1;
        }
        if INVARIANT_PREFIXES.iter().any(|p| lower.starts_with(p)) {
            *invariants.entry(lower).or_insert(0) += 1;
        }
    }

    LexemeSummary {
        sensor: best_token(&sensors),
        cognition: best_token(&cognition),
        actuator: best_token(&actuators),
        invariant: best_token(&invariants),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn xorshift_is_deterministic_and_handles_zero() {
        assert_ne!(xorshift64star(0), 0);
        assert_eq!(xorshift64star(42), xorshift64star(42));
        assert_ne!(xorshift64star(42), xorshift64star(43));
    }

    #[test]
    fn seeded_indices_produces_permutation() {
        let p1 = seeded_indices(5, 101);
        let p2 = seeded_indices(5, 101);
        assert_eq!(p1, p2);
        let mut sorted = p1.clone();
        sorted.sort();
        assert_eq!(sorted, vec![0, 1, 2, 3, 4]);
    }

    #[test]
    fn extract_lexemes_finds_all_four_allele_classes() {
        let text = "Scan files, evaluate risk, execute now, never bypass.";
        let res = extract_lexemes(text);
        assert_eq!(res.sensor.as_deref(), Some("scan"));
        assert_eq!(res.cognition.as_deref(), Some("evaluate"));
        assert_eq!(res.actuator.as_deref(), Some("execute"));
        assert_eq!(res.invariant.as_deref(), Some("never"));
    }

    #[test]
    fn batch_heterosis_applies_cross_genus_bonus() {
        let (ratio_cross, pass_cross) = batch_heterosis_score(4.0, 4.0, 5.0, false, 1.15);
        let (ratio_same, _) = batch_heterosis_score(4.0, 4.0, 5.0, true, 1.15);
        assert!(ratio_cross > ratio_same);
        assert!(pass_cross);
    }
}
