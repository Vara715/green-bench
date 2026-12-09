use std::env;
use std::fs::{self, File};
use std::io::{Read, Write};
use std::path::PathBuf;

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

fn main() {
    let file_size_mb = parse_arg::<usize>("--file-size-mb", 15);
    let block_size = 64 * 1024;
    let num_blocks = (file_size_mb * 1024 * 1024) / block_size;

    let mut temp_dir = env::temp_dir();
    let unique_id = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap()
        .as_millis();
    temp_dir.push(format!("greenbench_rust_io_{}", unique_id));
    let _ = fs::create_dir_all(&temp_dir);

    let src_path = temp_dir.join("benchmark_src.bin");
    let dst_path = temp_dir.join("benchmark_dst.bin");

    let pattern = b"GREENBENCH_ENERGY_BENCHMARK_PAYLOAD_DATA_BLOCK_0123456789ABCDEF";
    let mut block_buf = vec![0u8; block_size];
    for i in 0..block_size {
        block_buf[i] = pattern[i % pattern.len()];
    }

    let mut bytes_written: u64 = 0;
    let mut bytes_read: u64 = 0;

    // Write phase
    if let Ok(mut f_src) = File::create(&src_path) {
        for _ in 0..num_blocks {
            let _ = f_src.write_all(&block_buf);
            bytes_written += block_size as u64;
        }
        let _ = f_src.sync_all();
    }

    // Read and transform phase
    let mut checksum: u64 = 0;
    if let Ok(mut f_in) = File::open(&src_path) {
        if let Ok(mut f_out) = File::create(&dst_path) {
            let mut read_buf = vec![0u8; block_size];
            loop {
                match f_in.read(&mut read_buf) {
                    Ok(0) => break,
                    Ok(n) => {
                        bytes_read += n as u64;
                        for i in 0..n {
                            checksum = checksum.wrapping_add(read_buf[i] as u64);
                            if i < 256 {
                                read_buf[i] = !read_buf[i];
                            }
                        }
                        let _ = f_out.write_all(&read_buf[..n]);
                        bytes_written += n as u64;
                    }
                    Err(_) => break,
                }
            }
            let _ = f_out.sync_all();
        }
    }

    // Cleanup
    let _ = fs::remove_file(&src_path);
    let _ = fs::remove_file(&dst_path);
    let _ = fs::remove_dir_all(&temp_dir);

    let total_io = bytes_written + bytes_read;
    println!(
        "{{\"status\":\"success\",\"workload\":\"File Processing\",\"operations\":{},\"bytes_processed\":{},\"checksum\":\"{:x}\"}}",
        num_blocks * 2, total_io, checksum
    );
}
