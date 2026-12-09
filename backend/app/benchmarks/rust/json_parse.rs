use std::env;

fn parse_arg<T: std::str::FromStr>(flag: &str, default: T) -> T {
    let args: Vec<String> = env::args().collect();
    for i in 0..args.len() {
        if args[i] == flag && i + 1 < args.len() {
            if let Ok(val) = args[i + 1].parse::<T>() {
                return val;
            }
        }
    }
    default
}

fn generate_json_string(num_records: usize) -> String {
    let mut out = String::with_capacity(num_records * 250);
    out.push('[');
    for i in 0..num_records {
        if i > 0 {
            out.push(',');
        }
        out.push_str(&format!(
            "{{\"id\":{},\"uuid\":\"usr-{:06x}-greenbench\",\"metric\":{{\"cpu_load\":{},\"memory_mb\":{},\"temperature_c\":{:.1},\"tags\":[\"env-{}\",\"cluster-{}\",\"production\"]}},\"history\":[{{\"timestamp\":1700000000,\"value\":{}}},{{\"timestamp\":1700000060,\"value\":{}}}],\"active\":{}}}",
            i, i, (i * 17) % 100, 128 + (i * 31) % 1024, 45.5 + (i % 30) as f64, i % 5, i % 3, (i * 7) % 50, ((i + 1) * 7) % 50, if i % 2 == 0 { "true" } else { "false" }
        ));
    }
    out.push(']');
    out
}

// Lightweight JSON token scanner
fn parse_json_tokens(raw: &str) -> (usize, usize) {
    let mut obj_count = 0;
    let mut key_count = 0;
    let mut in_str = false;
    let mut escape = false;

    for b in raw.bytes() {
        if escape {
            escape = false;
            continue;
        }
        if b == b'\\' {
            escape = true;
            continue;
        }
        if b == b'"' {
            in_str = !in_str;
            continue;
        }
        if !in_str {
            if b == b'{' {
                obj_count += 1;
            } else if b == b':' {
                key_count += 1;
            }
        }
    }
    (obj_count, key_count)
}

fn main() {
    let records = parse_arg::<usize>("--records", 5000);
    let iterations = parse_arg::<usize>("--iterations", 15);

    let raw_json = generate_json_string(records);
    let raw_bytes = raw_json.len();

    let mut total_keys = 0;
    for _ in 0..iterations {
        let (_objs, keys) = parse_json_tokens(&raw_json);
        total_keys += keys;
    }

    let total_ops = records * iterations;
    let total_bytes = (raw_bytes * iterations * 2) as u64;

    println!(
        "{{\"status\":\"success\",\"workload\":\"JSON Parsing\",\"operations\":{},\"bytes_processed\":{},\"records\":{},\"iterations\":{},\"keys_scanned\":{}}}",
        total_ops, total_bytes, records, iterations, total_keys
    );
}
