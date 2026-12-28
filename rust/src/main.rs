#![forbid(unsafe_code)]

use std::env;
use std::io::{self, Read, Write};

use skill_breed_rs::{batch_heterosis_score, extract_lexemes};

fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 8);
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out
}

fn opt_json(v: &Option<String>) -> String {
    match v {
        Some(s) => format!("\"{}\"", json_escape(s)),
        None => "null".to_string(),
    }
}

fn handle_request(payload: &str) -> String {
    if let Some(text) = payload.strip_prefix("LEXEMES\n") {
        let res = extract_lexemes(text);
        return format!(
            "{{\"ok\":true,\"sensor\":{},\"cognition\":{},\"actuator\":{},\"invariant\":{}}}",
            opt_json(&res.sensor),
            opt_json(&res.cognition),
            opt_json(&res.actuator),
            opt_json(&res.invariant)
        );
    }
    if let Some(rest) = payload.strip_prefix("HETEROSIS\n") {
        let parts: Vec<&str> = rest.trim().split_whitespace().collect();
        if parts.len() == 5 {
            let sa: f64 = parts[0].parse().unwrap_or(1.0);
            let sb: f64 = parts[1].parse().unwrap_or(1.0);
            let hyb: f64 = parts[2].parse().unwrap_or(1.0);
            let same = parts[3] == "1";
            let thr: f64 = parts[4].parse().unwrap_or(1.15);
            let (ratio, passed) = batch_heterosis_score(sa, sb, hyb, same, thr);
            return format!(
                "{{\"ok\":true,\"ratio\":{ratio:.6},\"passed\":{}}}",
                if passed { "true" } else { "false" }
            );
        }
    }
    "{\"ok\":false,\"error\":\"Invalid command\"}".to_string()
}

fn run_worker() -> io::Result<()> {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut reader = io::BufReader::new(stdin.lock());
    let mut writer = io::BufWriter::new(stdout.lock());

    loop {
        let mut len_buf = [0u8; 4];
        match reader.read_exact(&mut len_buf) {
            Ok(()) => {}
            Err(e) if e.kind() == io::ErrorKind::UnexpectedEof => break,
            Err(e) => return Err(e),
        }
        let len = u32::from_be_bytes(len_buf) as usize;
        let mut buf = vec![0u8; len];
        reader.read_exact(&mut buf)?;
        let payload = String::from_utf8_lossy(&buf);
        let resp = handle_request(&payload);
        let resp_bytes = resp.as_bytes();
        writer.write_all(&(resp_bytes.len() as u32).to_be_bytes())?;
        writer.write_all(resp_bytes)?;
        writer.flush()?;
    }
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--version") {
        println!("skill-breed-rs {}", env!("CARGO_PKG_VERSION"));
        return;
    }
    if args.iter().any(|a| a == "--worker") {
        if let Err(e) = run_worker() {
            eprintln!("worker error: {e}");
            std::process::exit(1);
        }
        return;
    }
    eprintln!("Usage: skill-breed-rs [--version | --worker]");
    std::process::exit(2);
}
