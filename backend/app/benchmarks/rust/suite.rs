use crate::sha::digest;
use std::{env, fs, thread};

fn partition(key: &str, data: &[u8], start: usize, end: usize, n: usize) -> Vec<u8> {
    let mut out = Vec::new();
    match key {
        "matrix_mult" => {
            for i in start..end {
                for j in 0..n {
                    let sum: u32 = (0..n)
                        .map(|k| u32::from(data[i * n + k]) * u32::from(data[n * n + k * n + j]))
                        .sum();
                    out.extend(sum.to_le_bytes());
                }
            }
        }
        "sorting" => {
            out = data[start..end].to_vec();
            out.sort_unstable();
        }
        "json_parse" => {
            for line in std::str::from_utf8(data)
                .unwrap()
                .lines()
                .skip(start)
                .take(end - start)
            {
                // The fixture grammar is a JSON array of unsigned decimal byte values.
                let array = line.strip_prefix('[').unwrap().strip_suffix(']').unwrap();
                for number in array.split(',') {
                    out.push(number.parse::<u8>().unwrap());
                }
            }
        }
        _ => {
            for i in start..end {
                let block = &data[i * 256..(i + 1) * 256];
                if key == "hash_bench" {
                    out.extend(digest(block).as_bytes());
                } else {
                    let path = format!("file-{}", i);
                    fs::write(&path, block).unwrap();
                    let transformed: Vec<u8> =
                        fs::read(&path).unwrap().iter().map(|v| v ^ 0x5a).collect();
                    fs::write(&path, transformed).unwrap();
                    out.extend(fs::read(&path).unwrap());
                    fs::remove_file(path).unwrap();
                }
            }
        }
    }
    out
}
fn merge(a: Vec<u8>, b: Vec<u8>) -> Vec<u8> {
    let mut out = Vec::with_capacity(a.len() + b.len());
    let (mut i, mut j) = (0, 0);
    while i < a.len() && j < b.len() {
        if a[i] <= b[j] {
            out.push(a[i]);
            i += 1;
        } else {
            out.push(b[j]);
            j += 1;
        }
    }
    out.extend_from_slice(&a[i..]);
    out.extend_from_slice(&b[j..]);
    out
}
pub fn run(key: &str) {
    let args: Vec<usize> = env::args().skip(1).map(|s| s.parse().unwrap()).collect();
    let (w, n, seed) = (args[0], args[1], args[2]);
    let data = fs::read("input.bin").unwrap();
    let parts = thread::scope(|scope| {
        let handles: Vec<_> = (0..w)
            .map(|i| {
                let bytes = &data;
                scope.spawn(move || partition(key, bytes, i * n / w, (i + 1) * n / w, n))
            })
            .collect();
        handles
            .into_iter()
            .map(|h| h.join().unwrap())
            .collect::<Vec<_>>()
    });
    let count = parts.iter().filter(|p| !p.is_empty()).count();
    let output = if key == "sorting" {
        parts.into_iter().reduce(merge).unwrap()
    } else {
        parts.concat()
    };
    let unit = match key {
        "matrix_mult" => "output cells",
        "sorting" => "integers",
        "json_parse" => "documents",
        "hash_bench" => "blocks",
        _ => "files",
    };
    let work = if key == "matrix_mult" { n * n } else { n };
    println!(
        r#"{{"workload":"{key}","input_identifier":"{}","input_size":{n},"seed":{seed},"requested_workers":{w},"effective_workers":{count},"completed_work_units":{work},"work_unit_type":"{unit}","bytes_processed":{},"output_checksum":"{}","status":"success"}}"#,
        digest(&data),
        data.len(),
        digest(&output)
    );
}
