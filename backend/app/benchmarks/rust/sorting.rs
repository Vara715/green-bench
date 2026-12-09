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

fn generate_data(count: usize) -> Vec<u32> {
    let mut data = Vec::with_capacity(count);
    let mut state: u64 = 42;
    let a: u64 = 1664525;
    let c: u64 = 1013904223;
    let m: u64 = 4294967296; // 2^32

    for _ in 0..count {
        state = (a.wrapping_mul(state).wrapping_add(c)) % m;
        data.push(state as u32);
    }
    data
}

fn main() {
    let count = parse_arg::<usize>("--count", 1000000);
    let mut data = generate_data(count);

    data.sort();

    let mut checksum: u64 = 0;
    let limit = if count < 1000 { count } else { 1000 };
    for i in 0..limit {
        checksum = (checksum + data[i] as u64) % 1000000000;
    }

    println!(
        "{{\"status\":\"success\",\"workload\":\"Sorting\",\"operations\":{},\"checksum\":{}}}",
        count, checksum
    );
}
