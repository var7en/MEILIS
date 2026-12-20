use std::fmt::Write;
use std::path::PathBuf;

fn main() {
    let builder = PathBuf::from(std::env::var_os("CARGO_MANIFEST_DIR").unwrap());
    let source = builder.join("../../system/virt-armv7");
    let files = [
        "image.py", "initpack.py", "pack_disk.py", "early.h", "task_defs.h", "link.ld",
        "start.S", "task_entry.S", "task_program.S", "init_blob.S", "boot.c", "kernel.c",
        "platform.c", "mmu.c", "pages.c", "console.c", "task.c", "init_image.c",
        "ui/text_entry.h", "ui/tile_groups.h", "ui/tile_groups_ui.h", "ui/organizer_state.h", "ui/organizer_ui.h", "experiments/organizer/organizer.h", "experiments/organizer/text_input.h", "experiments/organizer/text_keyboard.h",
        "block.c", "diskfs.c", "ramfb.c", "keyboard.c", "programs/hello.S",
        "programs/longcalc.S", "programs/program.ld", "init-files/welcome.txt",
        "init-files/route.txt", "disk-files/welcome.txt", "disk-files/journal.txt",
        "experiments/persistence.c", "experiments/namespace_guest.c", "ui/font_atlas.h","ui/phone.h","ui/OFL-Inter.txt","ui/volume.h","ui/settings.h","ui/adaptive.h","ui/services.h","ui/tools.h","ui/rules.h","ui/bot.h","ui/puzzles.h","ui/levels.h","ui/puzzle_ui.h","ui/games.h","ui/pieces.h","ui/panels.h","ui/layout.h","ui/symbols.h",
    ];
    let mut embedded = String::from("const VIRTUAL_SOURCES: &[(&str, &[u8])] = &[\n");
    for name in files {
        let path = source.join(name);
        assert!(path.is_file(), "Missing ARMv7 build input: {}", path.display());
        println!("cargo:rerun-if-changed={}", path.display());
        writeln!(&mut embedded, "    ({name:?}, include_bytes!({:?})),", path).unwrap();
    }
    embedded.push_str("];\n");
    let output = PathBuf::from(std::env::var_os("OUT_DIR").unwrap()).join("virtual_sources.rs");
    std::fs::write(output, embedded).expect("write embedded ARMv7 source index");
    tauri_build::build();
}
