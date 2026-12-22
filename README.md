This repository contains files used to build the Pebble firmware that are not available under an Apache 2.0 license as the rest of the firmware code is.

## SF32LB52 LCPU patch

`sf32lb52/lcpu_patch_rev_b.c` is the patch as delivered by the vendor. The
firmware uses `sf32lb52/lcpu_patch_rev_b.h`, generated from it. When a new
patch arrives, replace the C file, regenerate the header and commit both:

```
python3 sf32lb52/gen_lcpu_patch.py sf32lb52/lcpu_patch_rev_b.c sf32lb52/lcpu_patch_rev_b.h
```

The script fails if the vendor file changes layout or install logic; review
the change before adapting the script.

Chip revision A3, the parts with a number for a line (SF32LB520 to
SF32LB527), takes another patch, `sf32lb52/lcpu_patch.c`, and the code its
LCPU runs from RAM, `sf32lb52/lcpu_52x.c`. Both are from the vendor SDK
(`drivers/cmsis/sf32lb52x` and `example/rom_bin/lcpu_general_ble_img`,
SiFli-SDK commit e848a99), under the Apache 2.0 license:

```
python3 sf32lb52/gen_lcpu_patch.py --series sf32lb52_rev_a sf32lb52/lcpu_patch.c sf32lb52/lcpu_patch_rev_a.h
python3 sf32lb52/gen_lcpu_patch.py --series sf32lb52_rev_a --image sf32lb52/lcpu_52x.c sf32lb52/lcpu_image_rev_a.h
```

## SF32LB57 LCPU patch

`sf32lb57/lcpu_patch.c` is the patch from the vendor SDK
(`drivers/cmsis/sf32lb57x/lcpu_patch.c`, SiFli-SDK commit f743c6e). The
firmware uses `sf32lb57/lcpu_patch.h`, generated from it the same way:

```
python3 sf32lb52/gen_lcpu_patch.py --series sf32lb57 sf32lb57/lcpu_patch.c sf32lb57/lcpu_patch.h
```

## Nordic SoftDevice Controller and MPSL

`nordic/softdevice_controller` and `nordic/mpsl` are the Bluetooth LE
controller and the multiprotocol service layer it runs on, for the nRF54L,
from sdk-nrfxlib (tag in each `VERSION` file). Only the libraries of the
nRF54L15 (`nrf54l`) and the nRF54LM20 (`nrf54lm`) are kept: the
peripheral-only and multirole controllers, the MPSL and its common front-end
module library, for the hard-float and softfp float ABIs. To update, copy the
`include` directories and those libraries from the new tag, and update
`VERSION`.

## Pebble Time display FPGA bitstream

`pebble/snowy/display.fpga` is the iCE40LP1K bitstream that drives the
display of the Pebble Time (snowy). It was released under the Apache 2.0
license with the original Pebble firmware source code, as a binary only.

The firmware embeds `pebble/snowy/display.fpga.sle`, the bitstream with its
zero runs encoded, which it decodes while programming the FPGA. Regenerate it
when the bitstream changes:

```
python3 pebble/snowy/sle.py pebble/snowy/display.fpga pebble/snowy/display.fpga.sle
```

## TI CC256x init scripts

`ti/TIInit_6.7.16.bts` is TI's init script (service pack) for the CC256xB,
combining the main script with its BLE add-on, from TI's Bluetooth service
packs (commit 3aa1d75 of coredevices/ti-bt-service-packs), under the TI
license in `ti/LICENSE`. The controller needs it after every power-up; its
name carries the firmware version the controller reports.

## AIC8800 Wi-Fi firmware

`aic8800/fmacfw_8800d80_u02.bin` and `aic8800/fmacfw_8800d80_h_u02.bin` are
the firmware of the AIC8800D80 Wi-Fi controllers, the AIC8800D40 modules
included, for the standard and the H parts (v6.9.1.1, build of Aug 18 2026).
They come from the SiFli SDK (commit 9281c03,
`customer/peripherals/wifi/aic8800d40-n/platform/fmac/fw`), which carries
them as arrays of 32-bit words, `fmacfw_8800d80_u02.h` and
`fmacfw_8800d80_h_u02.h`: the files here are those words in little-endian
order, unchanged. They are under the license in `aic8800/LICENSE.aic`, which
allows redistribution of the unmodified firmware. The controller has no
firmware of its own and loads one at every start.
