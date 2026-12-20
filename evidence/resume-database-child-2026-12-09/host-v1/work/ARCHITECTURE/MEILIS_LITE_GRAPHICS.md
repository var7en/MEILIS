# MEILIS Lite — графический стек и магнитное полотно

**Дата:** 2026-12-01  
**Статус:** исследовательское предложение; конкретный compositor, toolkit и GPU support не утверждены.

## 1. Требования

- Сохранить **магнитное полотно** как главную метафору MEILIS Experience: перемещение, привязка к узлам, resize, скрытие/восстановление карточек, панели и виджеты.
- Полотно должно работать в software-rendering режиме без GPU и не требовать MEILIS Mind.
- Удерживать framebuffer, compositor buffers, текстуры и временные копии в явном бюджете; поддерживать упрощённый visual/console fallback.
- Аппаратное ускорение включать только после подтверждения драйверов конкретного SoC, GPU и display controller вместе.

Полотно — UI/Experience feature, а не kernel или графическая подсистема ядра. Состояние/геометрия и проектный файл `.meilis` не должны зависеть от наличия 3D GPU.

## 2. Предлагаемая схема для исследования

```text
Experience shell (magnetic canvas, one primary session initially)
                 │ Wayland client/API boundary — if compositor is used
     Weston/libweston candidate, Pixman software renderer
                 │ DRM/KMS + evdev/libinput
        SoC display/DRM driver + panel/input drivers
                 │
     software output by default ── optional Mesa/EGL/GPU path
```

**Начальная цель:** один полноэкранный Experience shell с software-rendered canvas. Поскольку несколько canvas-карточек не равны нескольким OS windows, первый прототип может обходиться без полноценной multi-app window manager. Если позже потребуются независимые приложения/окна и изоляция UI-клиентов, Wayland compositor становится более обоснованным.

### Кандидаты

| Путь | Что даёт | Ограничения для Lite | Предварительная оценка |
|---|---|---|---|
| **DRM/KMS + Weston + Pixman** | Зрелая модель compositor, DRM/KMS output и input seat; Weston документирует Pixman как CPU-only renderer и DRM backend. | Стоимость памяти, пакетов, startup и seat management на 512 MiB не измерена; DRM/KMS и input drivers нужны отдельно. | Лучший кандидат для проверки полноценной compositor-архитектуры; не считать автоматически самым лёгким runtime. |
| **Direct DRM/KMS dumb buffers** | Прямой software render в dumb framebuffer, без window system; подходит одному shell/kiosk UI. | Нет управления несколькими клиентами/окнами; Experience должен сам организовать display/input lifecycle. | Хороший минимальный эксперимент для одного полноэкранного полотна; API/implementation choice не утверждён. |
| **LVGL DRM backend** | LVGL документирует software dumb-buffer, GBM и EGL варианты, прямой вывод через DRM/KMS; input подключается отдельно. | Это выбор UI toolkit и переписывание/адаптация интерфейса; возможности и соответствие сложному магнитному полотну надо оценить. | Полезный низкоресурсный кандидат для сравнения, не предписанный UI framework. |
| **fbdev** | Простейший legacy framebuffer output. | Ограниченная современная modesetting/compositor модель, поддержка зависит от board/kernel. | Recovery/compatibility path, если DRM/KMS недоступен; не долгосрочное обещание. |
| **GPU path через Mesa** | Может ускорить эффекты, blending и GPU-совместимые рендереры. | Зависит от GPU driver, kernel DRM, userspace Mesa/EGL, DMA buffer sharing и отдельного display driver; может увеличить memory footprint. | Опциональный путь после software baseline и реального device test. |

Weston documentation указывает DRM backend как standalone DRM/KMS+evdev вариант и Pixman renderer как полностью CPU-based. Это описывает возможности upstream-компонентов, а не их сборку или поддержку в MEILIS image.

## 3. ARMv7 / Mali-400 ограничения

- Mali-400 относится к **Utgard**; Mesa **Lima** — открытый community driver для Mali-4xx, который в первую очередь ориентирован на OpenGL ES 2.0. **Panfrost не является драйвером Mali-400**: он предназначен для более новых Mali поколений.
- GPU сам по себе не выводит кадр на экран. Mesa отдельно указывает, что требуется SoC display driver, который управляет output и совместно работает с GPU buffers. Для телефона также нужны корректные panel, display controller, memory sharing и device-tree support.
- Наличие Lima в upstream Mesa не подтверждает, что конкретные kernel, SoC, DRM display driver, панель и userspace комплект MEILIS совместимы.
- `GT-I9300` — только предполагаемый 1-GiB ARMv7 bring-up кандидат; Community GPU status не является результатом теста MEILIS.
- Текущий QEMU Stage 6.2/6.3 содержит CLCD failure для эмулируемого узла. Эти прогоны подтверждают boot/init, не graphics output.

## 4. Память графики: расчёт, не измерение

Минимальная оценка одного packed framebuffer: `width × height × bytes_per_pixel`. Она не включает stride alignment, вторые/третьи buffers, intermediate surfaces, glyph atlas, texture cache, compositor state, kernel allocations или GPU carve-outs.

| Разрешение | Формат | Один buffer | Три buffers |
|---|---|---:|---:|
| 480×854 | 32-bit RGBA/XRGB | 1.56 MiB | 4.69 MiB |
| 720×1280 | 32-bit RGBA/XRGB | 3.52 MiB | 10.55 MiB |
| 720×1280 | 16-bit RGB565 | 1.76 MiB | 5.27 MiB |

Это **арифметические оценки payload**, не замеры реального device или compositor. Количество scanout/render buffers следует получать из выбранного driver/output path и учитывать как графический резерв, не прибавляя его вслепую к Linux accounting counters, где возможен overlap.

### Lite-политика рендеринга — предлагаемая

- Software path — обязательная рабочая конфигурация, не аварийная заглушка.
- Сначала ограничить число полноэкранных буферов и больших offscreen surfaces; оценить partial/damage redraw, простые тени/анимации и снижение motion.
- Уметь уменьшать визуальные эффекты и частоту обновления до того, как система начнёт массово вытеснять cache или аварийно завершать Experience.
- Порог разрешения и число буферов назначать по фактическому display/device; не фиксировать 480×854 как универсальное требование.
- В случае GPU init/context failure запускать software renderer; если нет стабильного DRM/display path — переходить в документированный low-graphics/console mode.

## 5. Порядок проверки

1. Получить graphics-capable virtual/device test setup: зафиксировать display driver, DRM nodes, input, pixel formats и доступный backend. Нынешний VExpress CLCD результат для этого не подходит.
2. На сопоставимых 512/768/1024 MiB сценариях измерить idle/peak `MemAvailable`, compositor/Experience RSS, buffer allocation, frame latency/drop rate и возврат памяти при закрытии UI.
3. Сравнить software rendering и optional GPU acceleration на одинаковом canvas workload; не сравнивать QEMU TCG timing с физическим Cortex-A9.
4. Проверить resize/drag/snap, touch/keyboard navigation, high-contrast/reduced motion, выход из OOM/driver restart и cold startup.
5. Только затем выбрать Weston/client или direct DRM architecture. Для GPU — отдельно пройти SoC display pipeline, Lima/driver version, formats/modifiers, suspend/resume и sustained stability.

## 6. Источники

- [Linux kernel — DRM/KMS](https://docs.kernel.org/gpu/drm-kms.html): framebuffer/plane/CRTC/connector model and display pipeline.
- [Weston — Running Weston](https://wayland.pages.freedesktop.org/weston/toc/running-weston.html): DRM/evdev backend and Pixman software renderer.
- [Mesa — Lima](https://docs.mesa3d.org/drivers/lima.html): Mali Utgard support, API scope and separate display-driver requirement.
- [Mesa — Panfrost](https://docs.mesa3d.org/drivers/panfrost.html): separate Mali GPU driver family.
- [LVGL — DRM display driver](https://lvgl.io/docs/open/integration/embedded_linux/drivers/drm): dumb buffers, GBM, EGL and input limitations.
- [Linux kernel — fbdev](https://docs.kernel.org/fb/index.html): legacy framebuffer subsystem.
- Локальный hardware-context: [`FOUNDATION_RESEARCH.md` §4.5, §11.1](../FOUNDATION_RESEARCH.md); measurement caveat: [`STAGE_6_3_PERFORMANCE_AUDIT.md`](../experiments/linux-boot/STAGE_6_3_PERFORMANCE_AUDIT.md).
