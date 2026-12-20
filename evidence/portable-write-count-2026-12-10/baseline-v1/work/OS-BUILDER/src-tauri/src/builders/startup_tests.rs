use super::*;
use std::io::Cursor;
use std::sync::atomic::{AtomicUsize, Ordering};

static NEXT: AtomicUsize = AtomicUsize::new(0);
struct Fixture(PathBuf);
impl Fixture {
    fn new() -> Self {
        let path = std::env::temp_dir().join(format!("startup-log-test-{}-{}", std::process::id(), NEXT.fetch_add(1, Ordering::Relaxed)));
        fs::create_dir(&path).unwrap();
        Self(path)
    }
    fn path(&self, name: &str) -> PathBuf { self.0.join(name) }
}
impl Drop for Fixture {
    fn drop(&mut self) { fs::remove_dir_all(&self.0).unwrap(); }
}

#[test]
fn startup_file_size_boundaries() {
    let f = Fixture::new();
    let p = f.path("serial.log");
    for size in [0, 1, 1_999_999, 2_000_000] {
        let bytes = vec![b'x'; size];
        fs::write(&p, &bytes).unwrap();
        assert_eq!(read_startup_log(&p).unwrap(), bytes);
    }
    for size in [2_000_001, 4_000_000] {
        fs::write(&p, vec![b'x'; size]).unwrap();
        assert!(read_startup_log(&p).is_err(), "accepted {size} bytes");
    }
}

#[test]
fn startup_missing_and_byte_preservation() {
    let f = Fixture::new();
    assert_eq!(read_startup_log(&f.path("not-yet-created")).unwrap(), Vec::<u8>::new());
    let bytes = [0, 255, 128, b'\n', b'x'];
    fs::write(f.path("serial.log"), bytes).unwrap();
    fs::write(f.path("sentinel"), b"do not alter").unwrap();
    for _ in 0..4 { assert_eq!(read_startup_log(&f.path("serial.log")).unwrap(), bytes); }
    assert_eq!(fs::read(f.path("serial.log")).unwrap(), bytes);
    assert_eq!(fs::read(f.path("sentinel")).unwrap(), b"do not alter");
    assert_eq!(fs::read_dir(&f.0).unwrap().count(), 2);
}

#[test]
fn startup_rejects_directory() {
    let f = Fixture::new();
    assert!(read_startup_log(&f.0).is_err());
}

#[cfg(unix)]
#[test]
fn startup_rejects_static_symlinks() {
    use std::os::unix::fs::symlink;
    let f = Fixture::new();
    fs::write(f.path("target"), b"MEILIS VIRTUAL BOOT OK\nmeilis> ").unwrap();
    symlink(f.path("target"), f.path("link")).unwrap();
    symlink(f.path("absent"), f.path("dangling")).unwrap();
    assert!(read_startup_log(&f.path("link")).is_err());
    assert!(read_startup_log(&f.path("dangling")).is_err());
    assert_eq!(fs::read(f.path("target")).unwrap(), b"MEILIS VIRTUAL BOOT OK\nmeilis> ");
}

#[cfg(unix)]
#[test]
fn startup_rejects_static_fifo_without_opening() {
    let f = Fixture::new();
    let status = Command::new("/usr/bin/mkfifo").arg(f.path("pipe")).status().unwrap();
    assert!(status.success());
    assert!(read_startup_log(&f.path("pipe")).is_err());
}

#[test]
fn startup_reader_short_reads_and_consumption() {
    struct Chunked { bytes: Cursor<Vec<u8>>, chunk: usize, consumed: usize }
    impl Read for Chunked {
        fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
            let len = buf.len().min(self.chunk);
            let n = self.bytes.read(&mut buf[..len])?;
            self.consumed += n;
            Ok(n)
        }
    }
    assert_eq!(STARTUP_LOG_LIMIT, 2_000_000);
    for chunk in [1, 7, 4096] {
        for size in [1_999_999, 2_000_000, 2_000_001, 4_000_000] {
            let mut reader = Chunked { bytes: Cursor::new(vec![b'x'; size]), chunk, consumed: 0 };
            let result = read_startup_bytes(&mut reader);
            assert_eq!(result.is_ok(), size <= STARTUP_LOG_LIMIT);
            assert!(reader.consumed <= STARTUP_LOG_LIMIT + 1, "consumed {}", reader.consumed);
            if let Ok(bytes) = result { assert_eq!(bytes.len(), size); }
        }
    }
}

#[test]
fn startup_reader_preserves_errors() {
    struct Broken { remaining: usize }
    impl Read for Broken {
        fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
            if self.remaining == 0 { return Err(io::Error::new(io::ErrorKind::Other, "injected-startup-read")); }
            let n = buf.len().min(self.remaining);
            buf[..n].fill(b'x'); self.remaining -= n; Ok(n)
        }
    }
    for remaining in [0, 1, 4096, 2_000_000] {
        let error = read_startup_bytes(Broken { remaining }).unwrap_err();
        assert!(error.contains("injected-startup-read"));
    }
}

#[test]
fn startup_marker_matrix_and_invalid_utf8() {
    let f = Fixture::new(); let serial = f.path("serial"); let launch = f.path("launch");
    for boot in [false, true] { for prompt in [false, true] { for frame in [false, true] { for portrait in [false, true] {
        fs::write(&serial, format!("{}\n{}", if boot {"MEILIS VIRTUAL BOOT OK"} else {"BOOT"}, if prompt {"meilis> "} else {"meilis>"})).unwrap();
        fs::write(&launch, if frame {"prefix MEILIS FRAME suffix"} else {"FRAME"}).unwrap();
        assert_eq!(startup_logs_ready(&serial, &launch, portrait).unwrap(), boot && prompt && (!portrait || frame));
    } } } }
    fs::write(&serial, b"MEILIS VIRTUAL BOOT OK\nmeilis> \xff").unwrap();
    assert!(!startup_logs_ready(&serial, &launch, false).unwrap());
    fs::write(&serial, b"MEILIS VIRTUAL BOOT OK\nmeilis> ").unwrap();
    fs::write(&launch, b"MEILIS FRAME\xff").unwrap();
    assert!(!startup_logs_ready(&serial, &launch, true).unwrap());
    assert!(startup_logs_ready(&serial, &launch, false).unwrap());
    fs::remove_file(&launch).unwrap();
    assert!(!startup_logs_ready(&serial, &launch, true).unwrap());
    fs::write(&launch, vec![b'x'; STARTUP_LOG_LIMIT + 1]).unwrap();
    assert!(startup_logs_ready(&serial, &launch, true).is_err());
    assert!(startup_logs_ready(&serial, &launch, false).unwrap());
    fs::write(&serial, vec![b'x'; STARTUP_LOG_LIMIT + 1]).unwrap();
    assert!(startup_logs_ready(&serial, &launch, false).is_err());
}

#[test]
fn startup_diagnostic_stays_lossy_and_character_bounded() {
    assert_eq!(diagnostic(b" \n\t", "fallback"), "fallback");
    assert_eq!(diagnostic(b" x\xff \n", "fallback"), "x\u{fffd}");
    let long = format!("  {}  ", "я".repeat(5000));
    let out = diagnostic(long.as_bytes(), "fallback");
    assert_eq!(out.chars().count(), 4000);
    assert_eq!(out, "я".repeat(4000));
}

#[test]
fn startup_integration_bounded_reads_and_cleanup_order() {
    let source = include_str!("virtual_machine.rs");
    let start = source.split("    fn start(source:").nth(1).unwrap().split("fn cli_data_directory").next().unwrap();
    assert!(!start.contains("fs::read("));
    assert!(!start.contains("fs::read_to_string("));
    assert!(start.contains("read_startup_log(&launch_log)"));
    assert!(start.contains("startup_logs_ready(&serial_log, &launch_log, portrait)"));
    assert!(start.contains("Err(error) => break Err(error),"));
    let cleanup = start.split("        if let Err(error)=verified {").nth(1).unwrap();
    let kill = cleanup.find("child.kill()").unwrap();
    let wait = cleanup.find("child.wait()").unwrap();
    let refusal = cleanup.find("return Err(error);").unwrap();
    assert!(kill < wait && wait < refusal);
    assert!(start.contains("MEILIS did not reach its console. See {}."));
    assert!(start.contains("Duration::from_secs(25)"));
    assert!(start.contains("Duration::from_millis(100)"));
}
