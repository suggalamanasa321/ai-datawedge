# Workflow Input Feature - Implementation Guide

## Overview

The DataWedge Profile Chatbot now supports **Workflow Input** - an advanced data capture feature that includes OCR (Optical Character Recognition), image capture, and specialized text recognition capabilities.

## What is Workflow Input?

Workflow Input provides options to capture data beyond traditional barcode scanning:

- **Free-Form OCR** - Recognizes and extracts text from captured images
- **Picklist + OCR** - Captures both barcodes AND text in a single workflow
- **OCR Wedge** - Specialized OCR for specific use cases (license plates, IDs, VINs, etc.)
- **Image Capture** - Captures images with optional barcode highlighting

---

## Supported Workflow Input Types

### 1. Free-Form OCR
**Use Case:** Document processing, label reading, general text extraction

**Example User Requests:**
- "I need to scan invoices and extract text"
- "Create profile for reading text from documents"
- "OCR for warehouse labels"

**Parameters:**
- `input_source`: "IMAGER" or "CAMERA"
- `script`: "LATIN", "LATIN_AND_CHINESE", "LATIN_AND_JAPANESE", etc.
- `output_image`: "DISABLE", "FULL", "CROPPED" (default)
- `zoom`: 1-8 (camera zoom level)
- `session_timeout`: 0-60000 milliseconds (default: 15000)
- `illumination`: true/false

**Example Configuration:**
```json
{
  "profile_name": "DocumentScanner",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "FREE_FORM_OCR",
        "input_source": "CAMERA",
        "script": "LATIN",
        "output_image": "FULL",
        "session_timeout": 15000,
        "illumination": false
      }
    },
    {
      "name": "INTENT",
      "parameters": {
        "intent_action": "com.example.document.SCAN",
        "intent_delivery": 2
      }
    }
  ]
}
```

---

### 2. Picklist + OCR
**Use Case:** Mixed workflows requiring both barcode and text data

**Example User Requests:**
- "Profile for inventory that reads barcodes and serial numbers"
- "Scan products with both barcode and text description"
- "Mixed data capture - barcodes and printed text"

**Parameters:**
- `input_source`: "IMAGER" (default) or "CAMERA"
- `picklist_mode`: "OCR_OR_BARCODE", "OCR_ONLY", "BARCODE_ONLY"
- `text_structure`: "SINGLE_WORD", "SINGLE_LINE" (default)
- `ocr_confidence`: 0-100 (default: 75)
- `script`: "LATIN", etc.
- `output_image`: "DISABLE", "CROPPED" (default)

**Example Configuration:**
```json
{
  "profile_name": "InventoryPicklist",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "PICKLIST_OCR",
        "input_source": "IMAGER",
        "picklist_mode": "OCR_OR_BARCODE",
        "text_structure": "SINGLE_LINE",
        "ocr_confidence": 75,
        "script": "LATIN"
      }
    }
  ]
}
```

---

### 3. OCR Wedge - License Plate
**Use Case:** Automatic license plate recognition for parking enforcement, toll systems

**Example User Requests:**
- "Scan license plates for parking app"
- "Create profile for license plate recognition"
- "OCR for car plates"

**Parameters:**
- `input_source`: "CAMERA"
- `region_selection`: "US" or "EU"
- `output_image`: "FULL" (default) or "NONE"
- `session_timeout`: 10000 (default)

**Supported Regions:**
- US: All 50 states
- EU: Multiple European countries

**Example Configuration:**
```json
{
  "profile_name": "ParkingEnforcement",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "OCR_WEDGE_LICENSE_PLATE",
        "input_source": "CAMERA",
        "region_selection": "US",
        "output_image": "FULL",
        "session_timeout": 10000
      }
    }
  ]
}
```

---

### 4. OCR Wedge - Identification Document
**Use Case:** Scanning driver's licenses, national IDs, passports

**Example User Requests:**
- "Scan driver's license for age verification"
- "Read ID cards automatically"
- "Profile for passport scanning"

**Supported Documents:**
- Driver's Licenses: US, Canada, Europe, Australia, New Zealand
- National/Resident ID Cards: US, Europe, Mexico

**Extracted Fields:**
- Name, Date of Birth, Document Number, Address, Expiration Date, etc.

**Example Configuration:**
```json
{
  "profile_name": "IDScanner",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "OCR_WEDGE_IDENTIFICATION_DOCUMENT",
        "input_source": "CAMERA",
        "output_image": "FULL",
        "session_timeout": 10000
      }
    }
  ]
}
```

---

### 5. OCR Wedge - Vehicle Identification Number (VIN)
**Use Case:** Automotive inventory, vehicle inspection, dealerships

**Example User Requests:**
- "Scan VIN numbers from windshields"
- "Create profile for vehicle identification"
- "Read VIN for auto inventory"

**Characteristics:**
- 17 alphanumeric characters
- ISO 3779 compliant
- Horizontal or vertical format

**Example Configuration:**
```json
{
  "profile_name": "VINScanner",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "OCR_WEDGE_VIN",
        "input_source": "CAMERA",
        "output_image": "FULL"
      }
    }
  ]
}
```

---

### 6. OCR Wedge - Tire Identification Number (TIN)
**Use Case:** Tire tracking, automotive service centers

**Example User Requests:**
- "Read tire DOT numbers"
- "Scan TIN for tire tracking"
- "Profile for tire identification"

**TIN Types:**
- US_DOT_1 (Strict DOT)
- US_DOT_2
- UNIVERSAL
- COMMERCIAL
- TIRE_SIZE

**Example Configuration:**
```json
{
  "profile_name": "TireTracker",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "OCR_WEDGE_TIN",
        "tin_type": "US_DOT_2",
        "input_source": "CAMERA",
        "output_image": "FULL"
      }
    }
  ]
}
```

---

### 7. OCR Wedge - Shipping Container ID
**Use Case:** Logistics, port operations, freight tracking

**Example User Requests:**
- "Scan shipping container numbers"
- "Profile for container tracking"
- "Read BIC codes from containers"

**Supported Standards:**
- BIC-Code (ISO 6346) - horizontal and vertical
- ILU-Code (EN 13044-1) - horizontal

**Parameters:**
- `orientation`: "HORIZONTAL", "VERTICAL"
- `zoom`: 1-8

**Example Configuration:**
```json
{
  "profile_name": "ContainerTracking",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "OCR_WEDGE_SHIPPING_CONTAINER",
        "input_source": "CAMERA",
        "orientation": "HORIZONTAL",
        "zoom": 2,
        "output_image": "FULL"
      }
    }
  ]
}
```

---

### 8. OCR Wedge - Meter Reading
**Use Case:** Utility companies, field service

**Example User Requests:**
- "Read utility meters automatically"
- "Scan gas meter readings"
- "Profile for electric meter OCR"

**Meter Types Supported:**
- Analog meters (electricity, gas, water)
- Digital meters (LCD/LED displays, 7-segment)
- Dial meters (4-5 dials)
- Dot matrix displays

**Parameters:**
- `meter_type`: "ANALOG_DIGITAL_DOT_MATRIX" or "DIAL"

**Example Configuration:**
```json
{
  "profile_name": "MeterReader",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "OCR_WEDGE_METER",
        "meter_type": "ANALOG_DIGITAL_DOT_MATRIX",
        "input_source": "CAMERA",
        "output_image": "FULL"
      }
    }
  ]
}
```

---

### 9. Image Capture - Free-Form
**Use Case:** General image capture with barcode detection

**Example User Requests:**
- "Capture images and highlight barcodes"
- "Take photos with barcode detection"
- "Image capture for documentation"

**Parameters:**
- `decode_and_highlight_barcodes`: "OFF", "HIGHLIGHT", "DECODE_AND_HIGHLIGHT"

**Example Configuration:**
```json
{
  "profile_name": "ImageCapture",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "IMAGE_CAPTURE_FREE_FORM",
        "input_source": "CAMERA",
        "decode_and_highlight_barcodes": "DECODE_AND_HIGHLIGHT"
      }
    }
  ]
}
```

---

### 10. Image Capture - Document
**Use Case:** Document scanning with edge detection

**Example User Requests:**
- "Scan documents with edge highlighting"
- "Capture forms automatically"
- "Profile for receipt scanning"

**Parameters:**
- `barcode_presence`: "MANDATORY", "OPTIONAL"
- `document_highlight_mode`: "BORDER_ONLY", "FILL"
- `document_highlight_color`: Color value (e.g., "#00FF00")

**Example Configuration:**
```json
{
  "profile_name": "DocumentCapture",
  "plugins": [
    {
      "name": "WORKFLOW",
      "parameters": {
        "workflow_input_enabled": true,
        "workflow_type": "IMAGE_CAPTURE_DOCUMENT",
        "input_source": "CAMERA",
        "barcode_presence": "OPTIONAL",
        "document_highlight_mode": "FILL",
        "document_highlight_color": "#00FF00"
      }
    }
  ]
}
```

---

## Common Feedback Parameters

All Workflow Input types support feedback parameters:

```json
{
  "decode_audio_feedback": true,
  "decode_haptic_feedback": true,
  "decode_led_notification": true,
  "beep_volume_channel": "NOTIFICATION"
}
```

**Beep Volume Channel Options:**
- "RINGER" - Uses ringer volume
- "MUSIC_MEDIA" - Uses media volume
- "ALARMS" - Uses alarm volume
- "NOTIFICATION" - Uses notification volume (default)

---

## AI Chatbot Usage Examples

### Example 1: Simple Text Recognition
**User:** "I need to scan invoice numbers using OCR"

**Bot Response:** "Perfect! I'll create a Free-Form OCR profile for invoice scanning..."

**Generated Config:** Free-Form OCR with CAMERA input, LATIN script, FULL image output

---

### Example 2: License Plate Recognition
**User:** "Create a profile for parking enforcement that scans license plates"

**Bot Response:** "Got it! Setting up a License Plate OCR Wedge profile..."

**Generated Config:** OCR_WEDGE_LICENSE_PLATE with US region selection

---

### Example 3: Mixed Barcode and Text
**User:** "I need to scan products with both barcodes and serial numbers printed on them"

**Bot Response:** "I'll configure Picklist + OCR for you, which handles both barcodes and text..."

**Generated Config:** PICKLIST_OCR with OCR_OR_BARCODE mode

---

### Example 4: VIN Scanning
**User:** "Auto dealership app needs to read VIN from windshields"

**Bot Response:** "Creating a VIN scanner profile using OCR Wedge..."

**Generated Config:** OCR_WEDGE_VIN with CAMERA input

---

## Requirements

### Device Requirements:
- DataWedge 11.2 or higher
- Scanning framework 32.0.3.6 or higher
- Android 11 or higher
- SD660 platform or compatible Zebra device

### License Requirements:
- **Free-Form OCR & Picklist + OCR:** Mobility DNA Enterprise license
- **OCR Wedge Options:** Individual licenses required:
  - Mobility DNA License Plate OCR Wedge License
  - Mobility DNA Identification Documents OCR Wedge License
  - Mobility DNA Vehicle Identification Number OCR Wedge License
  - Mobility DNA Tire Identification Number OCR Wedge License
  - Mobility DNA Shipping Container ID OCR Wedge License
  - Mobility DNA Meter Reading OCR Wedge License

**Note:** DWDemo profile can test OCR Wedge features without a license.

---

## Testing Your Configuration

1. Generate the profile using the chatbot
2. Download the `.db` file
3. Copy to device: `/enterprise/device/settings/datawedge/`
4. Reboot device or restart DataWedge
5. Open DWDemo or your app to test

---

## Troubleshooting

### Common Issues:

**1. "License required" message**
- Wait for license initialization after device reboot
- Verify appropriate Mobility DNA license is installed

**2. OCR not capturing text**
- Ensure good lighting conditions
- Adjust zoom level if using camera
- Check script language matches text
- Verify input_source is appropriate (Camera for most OCR)

**3. Image capture not working**
- Confirm workflow_input_enabled is true
- Check session_timeout isn't too short
- Verify camera permissions

**4. Mixed barcode/text not working**
- Use Picklist + OCR instead of separate plugins
- Adjust ocr_confidence level if needed
- Check text_structure setting

---

## Reference

For complete technical documentation, visit:
https://techdocs.zebra.com/datawedge/15-0/guide/input/workflow/

---

## Summary

The Workflow Input feature dramatically expands the capabilities of DataWedge profiles beyond traditional barcode scanning. The AI chatbot now understands these advanced features and can intelligently generate appropriate configurations based on user requirements.

Simply describe your use case in natural language, and the chatbot will:
1. Identify the appropriate Workflow Input type
2. Set optimal parameters
3. Generate a complete, ready-to-deploy profile

**Example:** Just say "I need to scan license plates" and get a fully configured OCR Wedge profile!
