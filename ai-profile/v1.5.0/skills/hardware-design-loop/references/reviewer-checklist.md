# Downstream reviewer checklist

Run this in a **separate session** from the one that generated the board. Every finding needs evidence: coordinate, render capture, datasheet page, or measurement. Findings without evidence are discarded.

## Assemble

- [ ] Every connector opens toward free space; no enclosure wall, cable or fastener in its insertion path
- [ ] Mating connector orientation matches the cable that will actually be used
- [ ] Fasteners and standoffs reachable with a real driver; head clearance stated
- [ ] Tallest parts do not collide with the lid; keep-out listed with heights
- [ ] Assembly order is possible: can the last part go in after the first is fixed?

## Use

- [ ] Buttons, switches and LEDs are reachable and visible in the intended orientation
- [ ] Labels readable at the viewing angle, not under a finger or cable
- [ ] Status indication not blocked by the enclosure, light pipe or connector
- [ ] Units, polarity and pin 1 marked where a person could get it wrong

## Test and debug

- [ ] Test points exist on the rails and the critical signals; probe access from the edge
- [ ] Programming/debug header accessible without removing parts
- [ ] Serial/UART or log output reachable after assembly
- [ ] Current measurement point or jumper present; fuse replaceable
- [ ] Recovery path if firmware bricks (boot strap, reset, DFU)

### MCU migration and signed A/B updates

1. Inspect the actual target with `readelf -h app.elf` and `python -m esptool image-info app.bin` for Espressif images. Match architecture, chip ID and flash settings to the new part. Distinguish a standalone OTA app from a merged factory image or RAM test stub; a valid signature alone does not make either an OTA app.
2. Round-trip the partition CSV with the project's pinned ESP-IDF generator. For Secure Boot V2, run `python gen_esp32part.py --flash-size "$FLASH_SIZE" --offset "$TABLE_OFFSET" --secure v2 partitions.csv table.bin`, then repeat with `table.bin` as the sole positional argument. Compare decoded offsets and sizes to the bootloader and flashing configuration. Check each slot against the padded, signed application size, not the ELF size.
3. Use a disposable test key in a private temporary directory. Run `python -m espsecure verify-signature --version 2 --keyfile "$TEST_KEY" signed.bin` on a valid fixture, a copy with one payload bit flipped, and a copy missing its signature sector. Require success only for the original and confirm the rejection reasons, not just nonzero exits. Keep key material out of logs, archives and the product trust store.
4. Feed the sender's actual bytes into the receiver at minimum and negotiated ATT MTUs. Bound a single ordinary write to `MTU - 3` bytes including protocol headers. Assert byte-for-byte reassembly and rejection of duplicate, skipped, oversized and premature-final frames. Revoke authorization mid-transfer and check that reconnecting cannot reuse partial state. A direct parser test does not exercise the registered GATT handler.
5. For Rust `esp_app_desc!()` check the pinned macro’s default project name against the OTA sender. Derive a positive descriptor fixture from the device Cargo package rather than the host library or binary name, and test wrong-chip and wrong-name rejection before the first write. A rejected RAM stub alone can conceal a sender that rejects every real build. Recheck the actual signed app separately.
6. Report transport, signature policy, boot-state model and on-device execution separately. Trace the real authenticated handler to inactive-slot writes, device-side target/version/signature verification, boot selection, health confirmation and rollback. With bench authorization, verify debugger attach and recovery separately from an untethered update; interrupt transfer and reset before confirmation, then read back the running slot and version. A model with a supplied `verified` boolean does not exercise the verifier or persistent boot metadata.

## Power

- [ ] Power-up order and inrush considered; reverse polarity or OR-ing present
- [ ] Rail current budget stated per rail and checked against trace/via widths
- [ ] Isolation boundary (if any) physically respected: creepage, slot, no crossing
- [ ] Thermal path for dissipating parts; no electrolytic next to a heat source

## Manufacture

- [ ] Single-side assembly unless intended; fiducials present and not under parts
- [ ] Panel/break-away clearance and edge keep-outs respected
- [ ] Minimum track/via/hole consistent with the chosen fab profile
- [ ] Silkscreen not on pads; reference designators present and unique
- [ ] Fab outputs complete: all copper layers, outline, both masks, drill

## Field

- [ ] Cable bend radius and strain relief accounted for
- [ ] Metal parts not touchable at hazardous voltage; ESD path defined
- [ ] Environmental range (moisture, dust, vibration) stated
- [ ] Service access: what must be disassembled to replace the battery or a connector

## Reporting format

```
finding:
  rule: assemble|use|test|power|manufacture|field
  severity: error|warning|info
  where: refdes or coordinate or page
  evidence: render path | datasheet page | measurement
  fix: one sentence, specific
```
