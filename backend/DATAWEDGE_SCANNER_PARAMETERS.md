# DataWedge Scanner Input Parameters Reference
## Official Zebra TechDocs Parameter Specification

This document contains the complete parameter structure from Zebra DataWedge 15.0 Technical Documentation for generating database configurations.

---

## BARCODE PLUGIN - Scanner Input Parameters

### Core Scanner Parameters

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `scanner_input_enabled` | `true`, `false` | Enable/disable barcode scanner input |
| `scanner_selection` | `auto`, `0-n` (scanner index) | Scanner selection mode |
| `scanner_selection_by_identifier` | See Scanner Identifiers table | Scanner selection by friendly name |
| `configure_all_scanners` | `true`, `false` | Configure all scanners globally |

### Scanner Identifiers

| Scanner Identifier | Description |
|-------------------|-------------|
| `AUTO` | Automatic scanner selection |
| `INTERNAL_IMAGER` | Built-in imager scanner |
| `INTERNAL_LASER` | Built-in laser scanner |
| `INTERNAL_CAMERA` | Built-in camera scanner |
| `SERIAL_SSI` | Pluggable Z-back scanner for ET50/ET55 |
| `BLUETOOTH_SSI` | RS507 Bluetooth scanner |
| `BLUETOOTH_RS6000` | RS6000 Bluetooth scanner |
| `BLUETOOTH_DS2278` | DS2278 Bluetooth scanner |
| `BLUETOOTH_DS3678` | DS3678 Bluetooth scanner |
| `BLUETOOTH_DS8178` | DS8178 Bluetooth scanner |
| `BLUETOOTH_LI3678` | LI3678 Bluetooth scanner |
| `BLUETOOTH_ZEBRA` | Generic Zebra Bluetooth scanner |
| `PLUGABLE_SSI` | Serial SSI scanner RS429 (WT6000) |
| `PLUGABLE_SSI_RS5000` | Serial SSI scanner RS5000 (WT6000) |
| `USB_SSI_DS3608` | DS3608 pluggable USB scanner |
| `USB_TGCS_MP7000` | MP7000 grocery scanner scale |
| `USB_ZEBRA` | Generic Zebra USB scanner |

### Trigger Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `scanner_trigger_resource` | `LEFT`, `RIGHT`, `CENTER`, `GUN`, `PROXIMITY`, `KEY_MAPPER_SCAN`, `KEY_MAPPER_L1`, `KEY_MAPPER_R1`, `WIRED_LEFT`, `WIRED_RIGHT` | Trigger button assignment |
| `trigger-wakeup` | `true`, `false` | Wake device on trigger |
| `trigger_wakeup_scan` | `true`, `false` | Wake and scan on trigger |
| `barcode_trigger_mode` | `0` (Disabled), `1` (Enabled) | Trigger mode |

### Aim Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `aim_mode` | `on`, `off` | Aiming pattern mode |
| `aim_type` | `0` - Trigger<br>`1` - Timed Hold<br>`2` - Timed Release<br>`3` - Press And Release<br>`4` - Presentation<br>`5` - Continuous Read<br>`6` - Press and Sustain<br>`7` - Press and Continue<br>`8` - Timed Continuous | Aiming type |
| `aim_timer` | Integer `0-60000` | Aim timer in milliseconds |

### Beam Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `beam_timer` | Integer `0-60000` | Beam timeout in milliseconds |
| `Beam_Width` | `0` - Narrow<br>`1` - Normal<br>`2` - Wide | Beam width setting |

### Reader Mode Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `reader_mode` | `0` - Triggered Mode<br>`7` - Presentation Mode | Reader operation mode |
| `presentation_mode_sensitivity` | `80` - Low<br>`120` - Medium (default)<br>`160` - High | Presentation mode sensitivity |
| `scene_detect_qualifier` | `0` - None<br>`1` - Proximity Sensor Input | Scene detection qualifier |

### Power Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `power_mode` | `0` - Low Power Mode<br>`1` - Optimized Power Mode<br>`2` - High Power Mode<br>`3` - Always On | Scanner power mode |
| `low_power_timeout` | Integer `0-1000` | Low power timeout |
| `delay_to_low_power_mode` | `16` - 1 Second<br>`29` - 30 Seconds<br>`32` - 1 Minute<br>`37` - 5 Minutes | Delay before low power mode |

### Illumination Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `illumination_mode` | `off`, `torch` (On) | Illumination mode |
| `illumination_brightness` | Integer `0-10` | Illumination brightness level |

### Picklist Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `picklist` | `0` - Disabled<br>`1` - Enabled/HW picklist<br>`2` - Software Picklist | Picklist mode |

### Adaptive Scanning

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `Adaptive_Scanning` | `0` - Enable<br>`1` - Disable | Adaptive scanning |

### Scanning Mode

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `scanning_mode` | `1` - Single<br>`2` - UDI<br>`3` - MultiBarcode<br>`5` - Document Capture | Scanning mode selection |
| `multi_barcode_count` | Integer `2-100` | Number of barcodes to read |
| `instant_reporting_enable` | `true`, `false` | Enable instant reporting |
| `report_decoded_barcodes` | `true`, `false` | Report decoded barcodes |

### NextGen SimulScan Parameters

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `scanning_mode` | `3` - MultiBarcode<br>`5` - Document Capture | NextGen SimulScan mode |
| `doc_capture_template` | Template name | Document capture template |
| `common_barcode_dynamic_quantity` | Integer `1-100` (default 5) | Dynamic quantity |

### Barcode Timeout Settings

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `same_barcode_timeout` | Integer `0-5000` | Same barcode timeout (ms) |
| `different_barcode_timeout` | Integer `0-5000` | Different barcode timeout (ms) |

### LCD Mode

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `lcd_mode` | `0` - Disabled<br>`3` - Enabled | LCD mode for reading from screens |
| `mpd_mode` | `0` - Disable Mobile Phone Display<br>`3` - Enable Mobile Phone Display | Mobile phone display mode |

### Inverse Barcode

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `inverse_1d_mode` | `0` - Disable<br>`1` - Enable<br>`2` - Auto | Inverse 1D barcode reading |

### Decode Effort Levels

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `1d_marginless_decode_effort_level` | `0` - Level 0<br>`1` - Level 1<br>`2` - Level 2<br>`3` - Level 3 | 1D marginless decode effort |
| `poor_quality_bcdecode_effort_level` | `0` - Level 0<br>`1` - Level 1<br>`2` - Level 2<br>`3` - Level 3 | Poor quality barcode decode effort |
| `linear_security_level` | `1` - Security Short Or Codabar<br>`2` - Security All Twice<br>`3` - Security Long And Short<br>`4` - Security All Thrice | Linear security level |

### Viewfinder Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `viewfinder_mode` | `1` - Viewfinder Enabled<br>`2` - Static Reticle | Viewfinder mode |
| `viewfinder_size` | Integer `0-100` | Viewfinder size percentage |
| `viewfinder_posx` | Integer `0-100` | Viewfinder X position |
| `viewfinder_posy` | Integer `0-100` | Viewfinder Y position |

### Character Set Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `charset_name` | `AUTO`, `UTF-8`, `ISO-8859-1`, `Shift_JIS`, `GB18030` | Character set |
| `auto_charset_preferred_order` | String (e.g., "UTF-8;GB2312") | Preferred charset order |
| `auto_charset_failure_option` | `NONE`, `UTF-8`, `ISO-8859-1`, `Shift_JIS`, `GB18030` | Fallback charset |

### Code ID Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `code_id_type` | `0` - Code Id Type None<br>`1` - Code Id Type Aim<br>`2` - Code Id Type Symbol | Code ID type |

### Feedback Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `decode_audio_feedback_uri` | URI string | Audio feedback tone URI |
| `decode_haptic_feedback` | `true`, `false` | Haptic feedback on decode |
| `decoding_led_feedback` | `true`, `false` | LED feedback on decode |
| `volume_slider_type` | `0` - Ringer<br>`1` - Music and Media<br>`2` - Alarms<br>`3` - Notification | Volume channel for audio feedback |
| `good_decode_led_timer` | Integer `0-1000` | Good decode LED duration (ms) |

### Bluetooth Scanner Settings

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `bt_disconnect_on_exit` | `true`, `false` | Disconnect BT scanner on exit |
| `connection_idle_time` | Integer `0-1800` | Connection idle time (seconds) |
| `establish_connection_time` | Integer `30-60` | Connection establishment time |
| `remote_scanner_audio_feedback_mode` | Integer `0-3` | Remote scanner audio mode |
| `remote_scanner_led_feedback_mode` | Integer `0-3` | Remote scanner LED mode |
| `display_bt_address_barcode` | `true`, `false` | Display BT address barcode |
| `keep_pairing_info_after_reboot` | `0` - Disable<br>`1` - Enable | Keep pairing after reboot |

### Scanner Auto-Switch

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `auto_switch_to_default_on_event` | `0` - Disabled<br>`1` - On connect<br>`2` - On disconnect<br>`3` - On connect/disconnect | Auto-switch behavior |

### Decode Screen Notification

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `decode_screen_notification` | `true`, `false` | Show decode screen notification |
| `decode_screen_time` | Integer `500-1500` (default 1000) | Notification display time (ms) |
| `decode_screen_translucency` | `20`, `25`, `30`, `35` (default), `40`, `45`, `50` | Screen translucency level |

### DPM (Direct Part Mark) Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `dpm_mode` | `0` - Disabled<br>`1` - Mode 1<br>`2` - Mode 2 (default) | DPM mode |
| `dpm_illumination_control` | `0` - Direct<br>`11` - Indirect<br>`10` - Cycle (default) | DPM illumination control |

### Starting Focus Configuration

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `starting_focus` | `none` (default), `close`, `short`, `mid`, `long`, `extra_long` | Starting focus distance |
| `starting_focus_outdoor` | `none` (default), `close`, `short`, `mid`, `long`, `extra_long` | Outdoor starting focus |

### Digimarc

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `digimarc_decoding` | `true`, `false` | Enable Digimarc decoding |

### QR Launch

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `qr_launch_enable` | `true`, `false` | Enable QR code launch |
| `qr_launch_enable_qr_decoder` | `true`, `false` | Enable QR decoder for launch |
| `qr_launch_show_confirmation_dialog` | `true`, `false` | Show confirmation dialog |

### No Decode Time

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `nodecode_time` | Integer `0-180000` (increments of 1000) | No decode notification time |

### GS1 and Digital Link Parsing

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `gs1_parsing_enabled` | `true`, `false` | Enable GS1 parsing |
| `digital_link_parsing_enabled` | `true`, `false` | Enable Digital Link parsing |

### Weight Metric

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `m_bWeightMetric` | `0` - Lb<br>`1` - Kg | Weight metric unit |

### Minimum Scan Interval

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `minimum_scan_interval` | Integer `0-10000` (default 0) | Minimum interval between scans (ms) |

---

## UPC/EAN Parameters

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `databar_to_upc_ean` | `true`, `false` | Convert DataBar to UPC/EAN |
| `upc_enable_marginless_decode` | `true`, `false` | Enable marginless UPC decode |
| `upcean_security_level` | `0` - Level 0<br>`1` - Level 1<br>`2` - Level 2<br>`3` - Level 3 | UPC/EAN security level |
| `upcean_supplemental2` | `true`, `false` | Enable 2-digit supplemental |
| `upcean_supplemental5` | `true`, `false` | Enable 5-digit supplemental |
| `upcean_supplemental_mode` | `0` - No Supplementals<br>`1` - Supplemental Always<br>`2` - Supplemental Auto<br>`3` - Supplemental Smart<br>`4` - Supplemental 378-379<br>`5` - Supplemental 978-979<br>`6` - Supplemental 414-419-434-439<br>`7` - Supplemental 977 | Supplemental mode |
| `upcean_retry_count` | Integer `2-20` | Retry count |
| `upcean_linear_decode` | `true`, `false` | Linear decode |
| `upcean_bookland` | `true`, `false` | Bookland format |
| `upcean_coupon` | `true`, `false` | Coupon codes |
| `upcean_coupon_report` | `0` - Old Mode<br>`1` - New Mode<br>`2` - Both Modes | Coupon report mode |
| `upcean_ean_zero_extend` | `true`, `false` | EAN zero extend |
| `upcean_bookland_format` | `0` - Format ISBN-10<br>`1` - Format ISBN-13 | Bookland format |

---

## Barcode Highlighting Parameters

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `barcode_highlighting_enabled` | `true`, `false` | Enable barcode highlighting |
| `rule_name` | String | Name of highlighting rule |

### Criteria Bundle Structure
- **identifier** (ArrayList of Bundles):
  - `criteria_key`: `min_length`, `max_length`, `contains`, `ignore_case`
  - `criteria_value`: Corresponding value
- **symbology**: Array of decoder names

### Action Bundle Structure
- **actions** (ArrayList of Bundles):
  - `action_key`: `fillcolor`, `report`
  - `action_value`: Hex color value (e.g., "#FFFF0008")

---

## UDI Parameters

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `enable_udi_gs1` | `true`, `false` | Enable UDI GS1 |
| `enable_udi_hibcc` | `true`, `false` | Enable UDI HIBCC |
| `enable_udi_iccbba` | `true`, `false` | Enable UDI ICCBBA |

---

## OCR Parameters

| Parameter ID | Parameter Value | Description |
|-------------|-----------------|-------------|
| `decoder_ocr_a` | `true`, `false` | Enable OCR-A decoder |
| `decoder_ocr_b` | `true`, `false` | Enable OCR-B decoder |
| `decoder_micr` | `true`, `false` | Enable MICR E13B decoder |
| `decoder_us_currency` | `true`, `false` | Enable US Currency decoder |
| `ocr_orientation` | `0` - DEGREE_0 (default)<br>`1` - DEGREE_270<br>`2` - DEGREE_180<br>`3` - DEGREE_90<br>`4` - OMNIDIRECTIONAL | OCR text orientation |
| `ocr_lines` | `1` - LINE_1 (default)<br>`2` - LINE_2<br>`3` - LINE_3 | Number of lines to scan |
| `ocr_min_chars` | Integer `3-100` (default 3) | Minimum OCR characters |
| `ocr_max_chars` | Integer `3-100` (default 100) | Maximum OCR characters |
| `ocr_subset` | String (1-100 chars) | Custom character subset |
| `ocr_quiet_zone` | Integer `20-99` (default 50) | Quiet zone width |
| `ocr_template` | String (3-100 chars, default "99999999") | OCR template pattern |
| `ocr_check_digit_modulus` | Integer `1-99` (default 1) | Check digit modulus |
| `ocr_check_digit_multiplier` | String (1-100 chars, default "121212121212") | Check digit multiplier |
| `ocr_check_digit_validation` | `0` - None (default)<br>`1` - Product Add Right to Left<br>`2` - Digit Add Right to Left<br>`3` - Product Add Left to Right<br>`4` - Digit Add Left to Right<br>`5` - Product Add Right to Left Simple Remainder<br>`6` - Digit Add Right to Left Simple Remainder<br>`9` - Health Industry - HIBCC43 | Validation scheme |
| `inverse_ocr` | `0` - REGULAR_ONLY (default)<br>`1` - INVERSE_ONLY<br>`2` - AUTO_DISCRIMINATE | Inverse OCR mode |

---

## Database Generation Format

### Example Structure for Database:
```json
{
  "PLUGIN_CONFIG": {
    "PLUGIN_NAME": "BARCODE",
    "RESET_CONFIG": "true",
    "PARAM_LIST": {
      "scanner_selection": "auto",
      "scanner_input_enabled": "true",
      "decoder_code39": "true",
      "decoder_code128": "true",
      "aim_mode": "on",
      "beam_timer": "5000"
    }
  }
}
```

### Critical Notes for Database Generation:
1. **All parameter values must be strings** (e.g., "true", not true)
2. **scanner_selection**: Use "auto" or scanner index (0-n)
3. **scanner_selection_by_identifier**: Use identifiers from Scanner Identifiers table
4. **Multi-scanner mode**: Use ArrayList<Bundle> for PARAM_LIST
5. **Single scanner mode**: Use Bundle for PARAM_LIST
6. **All parameters are case-sensitive**

---

## Reference Links
- Official Documentation: https://techdocs.zebra.com/datawedge/latest/guide/api/setconfig/#scannerinputparameters
- Barcode Input Guide: https://techdocs.zebra.com/datawedge/latest/guide/input/barcode
- Decoders: https://techdocs.zebra.com/datawedge/latest/guide/decoders

---

**Document Version**: 1.0  
**Based on**: DataWedge 15.0 Technical Documentation  
**Last Updated**: January 5, 2026
