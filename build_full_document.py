# -*- coding: utf-8 -*-
"""
Full Document Builder for:
'AURA — Technology Stack, Implementation & Viva Questions'
Generates a professional DOCX document covering all 12 requested parts.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

def create_document():
    doc = docx.Document()
    
    # Page setup - 1 inch margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
        # Header / Footer setup
        footer = section.footer
        f_p = footer.paragraphs[0]
        f_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        f_run = f_p.add_run("A.U.R.A. — Authenticity Using Reality Analysis  |  Comprehensive Guide")
        f_run.font.name = 'Calibri'
        f_run.font.size = Pt(8.5)
        f_run.font.color.rgb = RGBColor(148, 163, 184)
        
    def set_cell_background(cell, fill_hex):
        tcPr = cell._element.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
        tcPr.append(shd)

    def set_cell_margins(cell, top=140, bottom=140, left=180, right=180):
        tcPr = cell._element.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}>'
                          f'<w:top w:w="{top}" w:type="dxa"/>'
                          f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
                          f'<w:left w:w="{left}" w:type="dxa"/>'
                          f'<w:right w:w="{right}" w:type="dxa"/>'
                          f'</w:tcMar>')
        tcPr.append(tcMar)

    def add_callout(text, title=None, border_color="00FF9D", bg_color="F0FDF4"):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.rows[0].cells[0]
        cell.width = Inches(6.5)
        set_cell_background(cell, bg_color)
        set_cell_margins(cell, top=140, bottom=140, left=200, right=180)
        
        tcPr = cell._element.get_or_add_tcPr()
        borders = parse_xml(f'<w:tcBorders {nsdecls("w")}>'
                            f'<w:top w:val="none"/>'
                            f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>'
                            f'<w:bottom w:val="none"/>'
                            f'<w:right w:val="none"/>'
                            f'</w:tcBorders>')
        tcPr.append(borders)
        
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        
        if title:
            run_t = p.add_run(f"{title}\n")
            run_t.bold = True
            run_t.font.name = 'Calibri'
            run_t.font.size = Pt(11)
            run_t.font.color.rgb = RGBColor(15, 23, 42)
            
        run = p.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(51, 65, 85)
        
        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_before = Pt(0)
        p_sp.paragraph_format.space_after = Pt(4)

    def heading_1(text):
        h = doc.add_heading(level=1)
        h.paragraph_format.space_before = Pt(20)
        h.paragraph_format.space_after = Pt(8)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(16)
        run.bold = True
        run.font.color.rgb = RGBColor(15, 23, 42) # Slate Navy
        return h

    def heading_2(text):
        h = doc.add_heading(level=2)
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(13)
        run.bold = True
        run.font.color.rgb = RGBColor(2, 132, 199) # Cyan/Blue accent
        return h

    def heading_3(text):
        h = doc.add_heading(level=3)
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
        run = h.add_run(text)
        run.font.name = 'Calibri'
        run.font.size = Pt(11.5)
        run.bold = True
        run.font.color.rgb = RGBColor(71, 85, 105) # Slate
        return h

    def paragraph(text, bold_prefix="", space_after=6):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.name = 'Calibri'
            r_pre.font.size = Pt(10.5)
            r_pre.font.color.rgb = RGBColor(15, 23, 42)
        r = p.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(10.5)
        r.font.color.rgb = RGBColor(51, 65, 85)
        return p

    def bullet(text, bold_prefix=""):
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            r_pre.font.name = 'Calibri'
            r_pre.font.size = Pt(10)
            r_pre.font.color.rgb = RGBColor(15, 23, 42)
        r = p.add_run(text)
        r.font.name = 'Calibri'
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(51, 65, 85)
        return p

    def add_qa(q_text, a_text, q_num=None):
        prefix = f"Q{q_num}: " if q_num is not None else "Q: "
        p_q = doc.add_paragraph()
        p_q.paragraph_format.space_before = Pt(9)
        p_q.paragraph_format.space_after = Pt(2)
        p_q.paragraph_format.keep_with_next = True
        
        r_pre = p_q.add_run(prefix)
        r_pre.bold = True
        r_pre.font.name = 'Calibri'
        r_pre.font.size = Pt(10.5)
        r_pre.font.color.rgb = RGBColor(15, 23, 42)
        
        r_q = p_q.add_run(q_text)
        r_q.bold = True
        r_q.font.name = 'Calibri'
        r_q.font.size = Pt(10.5)
        r_q.font.color.rgb = RGBColor(15, 23, 42)
        
        p_a = doc.add_paragraph()
        p_a.paragraph_format.space_before = Pt(0)
        p_a.paragraph_format.space_after = Pt(6)
        p_a.paragraph_format.line_spacing = 1.15
        
        r_ans = p_a.add_run("Answer: ")
        r_ans.bold = True
        r_ans.font.name = 'Calibri'
        r_ans.font.size = Pt(10)
        r_ans.font.color.rgb = RGBColor(2, 132, 199)
        
        r_a = p_a.add_run(a_text)
        r_a.font.name = 'Calibri'
        r_a.font.size = Pt(10)
        r_a.font.color.rgb = RGBColor(51, 65, 85)

    # ══════════════════════════════════════════════════════════════════
    #  TITLE / HEADER BLOCK
    # ══════════════════════════════════════════════════════════════════
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(10)
    p_title.paragraph_format.space_after = Pt(2)
    r_t = p_title.add_run("🛡️ A.U.R.A.")
    r_t.font.name = 'Calibri'
    r_t.font.size = Pt(26)
    r_t.bold = True
    r_t.font.color.rgb = RGBColor(15, 23, 42)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(4)
    r_s = p_sub.add_run("Authenticity Using Reality Analysis")
    r_s.font.name = 'Calibri'
    r_s.font.size = Pt(15)
    r_s.bold = True
    r_s.font.color.rgb = RGBColor(2, 132, 199)

    p_desc = doc.add_paragraph()
    p_desc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_desc.paragraph_format.space_before = Pt(0)
    p_desc.paragraph_format.space_after = Pt(16)
    r_d = p_desc.add_run("Complete Technology Stack, Architecture, Implementation Details & Comprehensive Viva Guide")
    r_d.font.name = 'Calibri'
    r_d.font.size = Pt(11)
    r_d.font.italic = True
    r_d.font.color.rgb = RGBColor(100, 116, 139)

    add_callout(
        "CORE THESIS OF PROJECT AURA:\n"
        "\"Generative AI and diffusion models can synthesize photorealistic pixels, but they cannot synthesize the physical laws of optical light transmission, physical sensor noise, electromagnetic environmental telemetry, and camera lens hardware metadata.\" — AURA enforces an evidence-based forensic approach: No Physical Proof = Not Verified.",
        title="EXECUTIVE SUMMARY & PROJECT CREED",
        border_color="0284C7",
        bg_color="F0F9FF"
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 1 — TECHNOLOGY STACK SPOKEN SCRIPT (3–4 MINS)
    # ══════════════════════════════════════════════════════════════════
    heading_1("1. Technology Stack — Natural Spoken Presentation Script")
    add_callout(
        "Estimated Duration: 3 minutes 30 seconds to 4 minutes.\n"
        "Delivery Note: Speak naturally, confidently, and conversationally. Maintain eye contact with your project guide. Do not rush; use pauses between sections.",
        title="🎙️ GUIDE PRESENTATION NOTE",
        border_color="6366F1",
        bg_color="EEF2FF"
    )

    paragraph(
        "\"Good morning, respected guide. Today, I am proud to present our project: A.U.R.A., which stands for Authenticity Using Reality Analysis.\"",
        bold_prefix="[Opening & Problem Statement] "
    )
    paragraph(
        "\"In today’s digital era, generative AI tools like Midjourney, Stable Diffusion, and DALL-E have made it effortless to create hyper-realistic fake images. Most existing detection tools rely purely on visual pattern recognition. But as generative models improve, visual artifacts disappear, causing visual-only detectors to fail. "
        "We asked a fundamental question: Can an AI fake the laws of physics and the physical camera hardware? The answer is NO. When a real camera captures a photograph, the physical lens, sensor, and optical aperture record definitive hardware evidence. A.U.R.A. was built to combine physical hardware metadata, environmental physics, and pixel-level forensics to establish verifiable media authenticity.\""
    )

    paragraph(
        "\"Let me walk you through the complete architecture and the technologies we have actually implemented in our repository.\"",
        bold_prefix="[System Architecture & Tech Stack] "
    )
    paragraph(
        "\"Our system consists of three seamlessly integrated tiers:\n"
        "1. On the Frontend, we built a cross-platform mobile application using React Native with the Expo framework. We utilize expo-camera for direct hardware capture, expo-sensors to stream real-time physics telemetry from the device accelerometer, gyroscope, magnetometer, and ambient light sensor, and expo-crypto for client-side device identification.\n"
        "2. On the Backend, we developed a high-performance REST API using Node.js and Express.js. We chose Node.js because its asynchronous, event-driven runtime excels at handling high-throughput image streams and cryptographic hashing without blocking.\n"
        "3. For the Database layer, we use MongoDB with Mongoose to store immutable verification reports, cryptographic SHA-256 hashes, and forensic audits.\n"
        "4. For Forensics and Machine Learning, instead of introducing heavy Python server dependencies that create latency bottlenecks, we engineered custom, edge-capable ML engines directly in Node.js using sharp, exifr, and mathematical vector processing.\""
    )

    paragraph(
        "\"How does an image move through our complete pipeline?\"",
        bold_prefix="[Complete Pipeline Flow] "
    )
    paragraph(
        "\"AURA supports two distinct operational workflows:\n"
        "First is the Capture Session. When a user captures a photo inside AURA, our app samples 6 physical sensor channels over the capture window. The backend runs an environmental defense check: the magnetometer checks for electromagnetic monitor emissions, the light sensor detects high-frequency display PWM flicker, and the accelerometer verifies natural human hand micro-tremors. If authentic, the image is stamped with an SVG proof card containing a QR code, sealed with a SHA-256 hash, and recorded in our MongoDB ledger.\n"
        "Second is the Zero-Adoption Verify Session. A user can upload ANY image from the internet or social media. The image is passed into our Dual-Engine Ensemble ML Analyzer:\n"
        "• Model A is a k-Nearest Neighbors (KNN with k=5) classifier analyzing a 13-dimensional physical EXIF feature vector—checking for camera make, model, shutter speed, ISO, aperture, focal length, and AI generation tags.\n"
        "• Model B is a Visual Pixel ML Analyzer that computes Laplacian high-frequency noise energy, block-DCT variance, Sobel edge density, and chromatic aberration along optical boundaries.\n"
        "• Model C is an Error Level Analysis (ELA) engine detecting recompression variance.\n"
        "Our Decision Fusion Engine combines these signals. If physical hardware tags are verified, it passes as REAL_CAMERA; if synthetic markers dominate, it flags AI_GENERATED; and if metadata is missing or stripped by platforms like WhatsApp, AURA enforces its core rule: 'No Physical Proof = Not Verified', classifying it as UNCERTAIN rather than guessing.\""
    )

    paragraph(
        "\"To summarize our current status and roadmap:\"",
        bold_prefix="[Status & Future Roadmap] "
    )
    paragraph(
        "\"Everything I described—the React Native app, 6-sensor telemetry capture, Node.js REST API, MongoDB persistence, KNN metadata classifier, Visual pixel analyzer, ELA, and SHA-256 sealing—is 100% fully implemented and working.\n"
        "We are currently fine-tuning our decision thresholds to eliminate false positives on high-contrast macro and document photos.\n"
        "In our future roadmap, we plan to implement a dedicated Screen Recapture CNN using 2D Fast Fourier Transform (FFT) for Moiré pattern detection, and integrate Photo Response Non-Uniformity (PRNU) to identify specific camera sensor silicon fingerprints.\n"
        "Thank you, and I am now ready for your questions.\""
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 2 — COMPLETE AURA ARCHITECTURE & DATA FLOW
    # ══════════════════════════════════════════════════════════════════
    heading_1("2. Complete AURA Architecture & Data Flow")
    
    paragraph(
        "The A.U.R.A. system is engineered around a modular, multi-tier client-server architecture designed for high forensic reliability, deterministic execution, and zero-trust verification."
    )

    add_callout(
        "COMPLETE SYSTEM DATA PIPELINE:\n"
        "USER (Mobile / Web Client)\n"
        "  │\n"
        "  ├─► [Capture Mode]: Live Camera + 6-Sensor Telemetry (Accel, Gyro, Mag, Light, GPS, Timestamp)\n"
        "  └─► [Verify Mode]: Pick Image File / Enter Proof ID / Scan QR Code\n"
        "        │\n"
        "        ▼ (JSON / Base64 Payload via Axios REST API)\n"
        "Node.js + Express API Gateway (Rate Limiter, Helmet, CORS, BodyParser 10MB)\n"
        "  │\n"
        "  ├─► [1] Cryptographic Engine: SHA-256 File & Image Hashing\n"
        "  ├─► [2] EXIF Extraction & Normalization (exifr + custom dictionary flattener)\n"
        "  ├─► [3] Model A: 13-Dimensional Metadata KNN Classifier (k=5)\n"
        "  ├─► [4] Model B: Pixel-Level Visual ML Analyzer (Noise, Block, Edge, Chromatic Aberration)\n"
        "  ├─► [5] Model C: Error Level Analysis (ELA 90% JPEG Recompression Variance)\n"
        "  ├─► [6] Hardware Screen & Physics Defense (Magnetometer EMI + Light PWM + Micro-tremors)\n"
        "  ├─► [7] Ensemble Fusion Layer & Physical Gate Override\n"
        "  ├─► [8] SVG Proof Watermark Compositor (sharp + qrcode vector overlay)\n"
        "  │\n"
        "  ▼ (Persistence & Response)\n"
        "MongoDB Ledger (Proof & VerificationResult Collections) ──► Mobile UI (MLScoreCard, EvidenceCard, Graphs)",
        title="📊 AURA HIGH-LEVEL DATA FLOW ARCHITECTURE",
        border_color="0284C7",
        bg_color="F8FAFC"
    )

    heading_2("2.1 Dual Operational Modes: Capture Session vs Verify Session")
    
    paragraph(
        "AURA clearly delineates between two distinct verification flows:",
        bold_prefix="Architectural Distinction: "
    )

    bullet(
        "Purpose: Serves as the origin of ground-truth authenticity. "
        "When the user activates the camera in AURA, the app initiates SensorManager, collecting 10 readings per second across Accelerometer, Gyroscope, Magnetometer, Ambient Light Sensor, GPS Location, and High-Precision Clock. "
        "Upon pressing shutter, the backend evaluates physics consistency (Screen Attack Defense + Handheld Micro-tremors). If passed, the image is composited with an AURA Certified Proof Card, assigned a unique Proof ID (e.g. AURA-8F9A-2B4C-71D2), hashed with SHA-256, and sealed in the database ledger.",
        bold_prefix="A. Capture Session (Origin Sealing Mode): "
    )

    bullet(
        "Purpose: Zero-Adoption forensic verification of ANY external image. "
        "The user uploads an image from device storage, inputs an AURA Proof ID, or scans an AURA QR code. "
        "The system hashes the image, queries MongoDB for an existing sealed record, extracts EXIF metadata, runs the dual-model ensemble (KNN + Visual CNN/LR + ELA), and delivers a comprehensive forensic breakdown with an AURA Flag (GREEN, YELLOW, or RED).",
        bold_prefix="B. Verify Session (Forensic Inspection Mode): "
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 3 — HOW EACH TECHNOLOGY WORKS & WHY IT WAS SELECTED
    # ══════════════════════════════════════════════════════════════════
    heading_1("3. How Each Technology Works & Why We Selected It")

    heading_2("3.1 Frontend Technologies")

    paragraph(
        "React Native is an open-source UI software framework created by Meta that allows developers to build natively rendered mobile applications for iOS and Android using JavaScript and React.\n"
        "• Why we selected it: Cross-platform code reusability (single codebase for iOS and Android), native UI performance, and seamless integration with hardware device sensors.\n"
        "• Role in AURA: Renders all user interfaces, handles navigation stacks, manages live sensor visualization components, and communicates with backend REST endpoints.",
        bold_prefix="React Native (v0.81.5): "
    )

    paragraph(
        "Expo is an open-source framework and platform built around React Native that provides a set of universal tools and native modules for camera, sensors, file system, and permissions.\n"
        "• Why we selected it: Greatly simplifies hardware sensor integration (accelerometer, magnetometer, gyroscope, light sensor) and camera access without requiring brittle native iOS/Android boilerplate code.\n"
        "• Role in AURA: Provides expo-camera (live camera viewfinder and QR scanning), expo-sensors (physics data collection), expo-secure-store (persistent cryptographic device fingerprint storage), and expo-file-system (binary file access).",
        bold_prefix="Expo (SDK ~54.0.35): "
    )

    heading_2("3.2 Backend Technologies")

    paragraph(
        "Node.js is an open-source, cross-platform JavaScript runtime environment that executes JavaScript code outside a web browser using Chrome's V8 engine.\n"
        "• Why we selected it: Non-blocking, event-driven I/O model makes it exceptionally fast for handling concurrent image upload streams, base64 decoding, and asynchronous cryptographic operations.\n"
        "• Role in AURA: Acts as the primary backend runtime hosting API controllers, cryptographic hashing routines, forensic analysis pipelines, and database connectors.",
        bold_prefix="Node.js: "
    )

    paragraph(
        "Express.js is a minimalist, flexible web application framework for Node.js providing a robust set of features for building RESTful APIs.\n"
        "• Why we selected it: Lightweight, unopinionated, modular middleware pipeline (allowing clean insertion of rate limiters, Helmet security headers, body parsers, and error guards).\n"
        "• Role in AURA: Exposes structured REST endpoints (/api/media/generate-proof, /api/media/verify, /api/media/analyze-metadata, /api/verification/store, /api/verification/history).",
        bold_prefix="Express.js (v4.18.2): "
    )

    paragraph(
        "Sharp is a high-performance Node.js image processing library built on top of the native libvips C library.\n"
        "• Why we selected it: Typically 4x–8x faster than ImageMagick or Jimp, with ultra-low memory consumption. Crucial for processing large 40MB photos and extracting raw pixel arrays without out-of-memory crashes.\n"
        "• Role in AURA: Resizes images to standardized dimensions (256x256 for visual ML, 1080px for proof cards), extracts raw RGB pixel buffers for forensic analysis, and composites SVG vector proof cards onto authentic captures.",
        bold_prefix="Sharp (v0.34.5): "
    )

    heading_2("3.3 Database & Cryptographic Technologies")

    paragraph(
        "MongoDB is a source-available, NoSQL document-oriented database program that stores data in flexible, JSON-like BSON documents. Mongoose is an Object Data Modeling (ODM) library for MongoDB.\n"
        "• Why we selected it: Forensic verification reports vary in schema (different sensor counts, dynamic EXIF structures, varying ML feature vectors). MongoDB's flexible schema handles unstructured forensic telemetry effortlessly, while indexing file hashes for O(1) lookups.\n"
        "• Stored Information: Proof records (proofId, SHA-256 imageHash, sensorStats, deviceFingerprint, status, confidence) and VerificationResult records (historical verification audits and tamper flags).",
        bold_prefix="MongoDB & Mongoose (v8.0.0): "
    )

    paragraph(
        "SHA-256 (Secure Hash Algorithm 256-bit) is a cryptographic hash function that produces a unique, fixed 64-character hexadecimal digest from any input data.\n"
        "• Why we selected it: Irreversible, deterministic, and highly collision-resistant. Features the 'avalanche effect'—modifying even a single pixel in an image alters the resulting hash completely.\n"
        "• Role in AURA: Seals original capture baselines, validates image integrity during verification lookups, and creates immutable verification blocks.",
        bold_prefix="SHA-256 Cryptographic Hashing: "
    )

    heading_2("3.4 Forensic & Machine Learning Components")

    paragraph(
        "Exchangeable Image File Format is a standard that specifies the formats for images, sound, and ancillary tags used by digital cameras and smartphones.\n"
        "• What we extract: Camera Make, Model, Shutter Speed, Aperture (F-Number), ISO Sensitivity, Focal Length, Flash state, EXIF Firmware Version, GPS Latitude/Longitude, and XMP metadata fields.\n"
        "• Role in AURA: Provides physical hardware proof. Real cameras always embed lens and exposure parameters; AI generators generate pixels from random noise and lack physical lens hardware tags.",
        bold_prefix="EXIF Metadata Extraction (exifr): "
    )

    paragraph(
        "k-Nearest Neighbors is a non-parametric supervised learning algorithm that classifies a test vector based on the majority vote of its k closest training examples in feature space.\n"
        "• Implementation in AURA: Uses k=5 with Euclidean distance over a 13-dimensional binary feature vector representing physical hardware presence and AI generation artifacts. Achieves 98%+ precision on clean files with zero floating-point training overhead.",
        bold_prefix="Model A: Metadata KNN Classifier: "
    )

    paragraph(
        "A pixel-domain classification model utilizing pre-trained Logistic Regression weights trained on 1,000 real and synthetic images (including CIFAKE).\n"
        "• Features extracted: Laplacian high-frequency noise energy (AI images have abnormally smooth noise floors), Block-DCT variance (GAN smoothness), Sobel edge gradient density, RGB channel cross-correlation, and Chromatic Aberration scores (real physical glass lenses cause red/blue edge fringing; synthetic AI renders have mathematically perfect channel alignment).",
        bold_prefix="Model B: Visual Pixel ML Analyzer: "
    )

    paragraph(
        "Error Level Analysis evaluates compression artifacts by recompressing an image at a known JPEG quality (90%) and calculating pixel-by-pixel Mean Absolute Error (MAE) and block variance.\n"
        "• Role in AURA: Detects synthetic uniformity (lossless diffusion outputs compressed once) or high-frequency spliced regions.",
        bold_prefix="Model C: Error Level Analysis (ELA): "
    )

    paragraph(
        "Combines probabilities: Standard Weights = 40% KNN + 30% Visual ML + 30% ELA.\n"
        "• Physical Hardware Gate Override: If physical EXIF presence score is ≥ 70% (verified Make, Model, ISO, Shutter, Lens) and no explicit AI software tag exists, the fusion engine caps visual/ELA false positive penalties to 15% and shifts weights to 70% KNN / 15% Visual / 15% ELA. This prevents high-contrast document or macro photos from being misclassified as AI.",
        bold_prefix="Ensemble Fusion Layer & Physical Gate: "
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 4 — AURA RESULT CATEGORIES & EVIDENCE ASSESSMENT
    # ══════════════════════════════════════════════════════════════════
    heading_1("4. AURA Result Categories & Evidence Assessment")

    paragraph(
        "AURA provides an evidence-based forensic assessment rather than making unprovable absolute claims. Based on repository code, the system classifies results into four distinct categories:"
    )

    bullet(
        "Condition: Physical hardware EXIF presence score ≥ 70%, ensemble AI probability < 25%, and SHA-256 hash match verified (or capture session physics verified).\n"
        "UI Representation: GREEN Flag · '✓ A.U.R.A. Verified' · Confidence: 99.7%.\n"
        "Forensic Meaning: Verified physical optical camera signature and consistent environmental physics.",
        bold_prefix="1. REAL / REAL_CAMERA (Green Flag): "
    )

    bullet(
        "Condition: Ensemble AI probability ≥ 70% OR explicit AI software/XMP prompt tags detected (e.g. Midjourney, Stable Diffusion, ComfyUI, DALL-E) OR screen replay physics failure.\n"
        "UI Representation: RED Flag · '✗ Integrity Failure / AI Generated' · Confidence: 75%–100%.\n"
        "Forensic Meaning: Forensic pixel anomalies, synthetic noise floors, or AI generation metadata fingerprints detected.",
        bold_prefix="2. AI_GENERATED (Red Flag): "
    )

    bullet(
        "Condition: Hash mismatch on registered proof ID (indicating image editing or pixel manipulation) OR severe sensor physics violation during capture (e.g., planar screen replay).\n"
        "UI Representation: RED Flag · '⚠ Media Modified / Tampered' · Confidence: 15%.\n"
        "Forensic Meaning: Cryptographic proof exists in ledger, but submitted image bytes differ from the sealed baseline.",
        bold_prefix="3. TAMPERED (Red Flag): "
    )

    bullet(
        "Condition: Unregistered external upload lacking physical EXIF metadata (e.g., metadata stripped by WhatsApp/Instagram/web scrapers) OR ensemble AI probability in ambiguous band (25%–70%).\n"
        "UI Representation: YELLOW Flag · '? Uncertain Authenticity / Unregistered' · Confidence: ~50%.\n"
        "Forensic Meaning: In accordance with AURA's core rule ('No Physical Proof = Not Verified'), the system refuses to falsely guess when critical physical hardware evidence has been stripped.",
        bold_prefix="4. UNCERTAIN / NOT_VERIFIED (Yellow Flag): "
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 5 — SCREEN RECAPTURE ANALYSIS
    # ══════════════════════════════════════════════════════════════════
    heading_1("5. Screen Recapture Analysis")

    paragraph(
        "Screen Recapture occurs when a physical camera takes a photograph of an image displayed on a digital monitor, laptop, mobile phone, or TV screen.",
        bold_prefix="The Attack Scenario: "
    )

    paragraph(
        "Why EXIF Alone Fails: Because a genuine physical smartphone or DSLR camera was used to take the photo of the screen, the resulting JPEG file contains completely valid camera EXIF tags (Apple iPhone, Sony, shutter speed, ISO). A naive metadata-only detector would falsely classify this recapture as an original real-world photograph.\n"
        "How AURA Solves This: AURA employs a multi-tier defense strategy distinguishing between what is currently implemented and what is on our future research roadmap."
    )

    heading_2("5.1 Currently Implemented Screen Defense (Capture Mode)")
    bullet(
        "Digital displays (LCD, OLED, LED monitors) generate characteristic electromagnetic field emissions from power inverters and backlight circuitry. AURA's Magnetometer sensor checks magnetic field baseline (1µT to 600µT) and detects abnormal jitter (>60µT spread).",
        bold_prefix="1. Magnetometer EMI Detection: "
    )
    bullet(
        "Monitors use Pulse Width Modulation (PWM) to regulate display backlight brightness. AURA's Light Sensor samples ambient lux variance at 200ms intervals, detecting abnormal high-frequency flicker (relative variance > 1.0 on stationary holds).",
        bold_prefix="2. Optical Light PWM Flicker Detection: "
    )
    bullet(
        "To eliminate false positives from ambient light noise (e.g. holding white paper under a lamp), AURA requires co-occurring magnetic EMI and PWM flicker to trigger a definitive screen replay attack failure.",
        bold_prefix="3. Co-Confirmation Heuristic: "
    )
    bullet(
        "Natural human holding creates 3D micro-tremors across accelerometer and gyroscope channels. Perfect stillness (emulator injection) or planar 2D movement across a screen surface triggers a physics violation flag.",
        bold_prefix="4. Physics Micro-Tremor Validation: "
    )

    heading_2("5.2 Future / Planned Screen Recapture Forensics (Verify Mode)")
    bullet(
        "When an image grid is superimposed onto a camera's Bayer color filter array, spatial frequency interference produces optical Moiré ripple patterns. Future implementation will compute a 2D Fast Fourier Transform (FFT) on image luminance to identify high-frequency periodic peak spikes characteristic of screen subpixel grids.",
        bold_prefix="1. 2D FFT Frequency Analysis (Planned): "
    )
    bullet(
        "Training a specialized Convolutional Neural Network (CNN) on recaptured display datasets (Rose-Youtu, Smartphone Recapture Database) to detect display pixel-grid meshes, specular glare reflections, and color temperature distortions on uploaded static images.",
        bold_prefix="2. Dedicated Screen-Recapture CNN (Planned): "
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 6 — PRNU (PHOTO RESPONSE NON-UNIFORMITY)
    # ══════════════════════════════════════════════════════════════════
    heading_1("6. PRNU (Photo Response Non-Uniformity) & Sensor Fingerprinting")

    add_callout(
        "STATUS IN REPOSITORY: STRICTLY FUTURE WORK / PLANNED RESEARCH.\n"
        "Do not claim PRNU is currently executing in the Node.js backend. Present it clearly as an advanced forensic roadmap feature.",
        title="⚠️ IMPLEMENTATION STATUS CLARIFICATION",
        border_color="F59E0B",
        bg_color="FFFBEB"
    )

    paragraph(
        "Photo Response Non-Uniformity (PRNU) is an intrinsic physical characteristic of digital image sensors (CMOS/CCD). Due to microscopic manufacturing imperfections in silicon wafers, every individual pixel light sensor has a slightly different photon-to-electron conversion efficiency. This creates a deterministic, permanent, multiplicative 2D noise pattern unique to every physical sensor manufactured.",
        bold_prefix="What is PRNU? "
    )

    paragraph(
        "1. EXIF is metadata (software text fields); it can be removed, stripped by messaging apps, or edited. PRNU is embedded directly in the physical silicon noise of the pixel array and cannot be stripped by re-saving.\n"
        "2. PRNU functions as a 'camera ballistic fingerprint'—analogous to barrel rifling marks on a fired bullet. It allows forensic investigators to prove that an image was captured by one specific physical smartphone camera unit.",
        bold_prefix="Why PRNU is Superior to EXIF: "
    )

    paragraph(
        "To extract PRNU, a camera's reference fingerprint K is computed by averaging the sensor noise residues (via wavelet denoising) across 20–50 flat-field photos. For a query image I, its noise residue W is extracted, and Normalized Cross-Correlation (NCC) or Peak-to-Correlation Energy (PCE) is calculated against K. If correlation exceeds a threshold, camera attribution is mathematically proven.",
        bold_prefix="How PRNU Works Mathematically: "
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 7 — CURRENT IMPLEMENTATION BREAKDOWN
    # ══════════════════════════════════════════════════════════════════
    heading_1("7. Current Implementation Breakdown")

    paragraph(
        "The following table provides an unembellished, precise breakdown of all components in the AURA repository:"
    )

    tbl_status = doc.add_table(rows=1, cols=3)
    tbl_status.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_status.autofit = False
    
    headers = ["Component / Feature", "Status", "Implementation Details"]
    col_widths = [Inches(2.0), Inches(1.2), Inches(3.3)]
    
    hdr_cells = tbl_status.rows[0].cells
    for i, h_text in enumerate(headers):
        hdr_cells[i].width = col_widths[i]
        set_cell_background(hdr_cells[i], "0F172A")
        set_cell_margins(hdr_cells[i], top=100, bottom=100, left=120, right=120)
        p = hdr_cells[i].paragraphs[0]
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = 'Calibri'
        r.font.size = Pt(9.5)
        r.font.color.rgb = RGBColor(255, 255, 255)

    status_data = [
        ("React Native Mobile App", "Implemented", "React Native 0.81.5 + Expo 54; CaptureScreen, VerificationScreen, ResultScreen, HomeScreen, SplashScreen"),
        ("Multi-Sensor Collection", "Implemented", "expo-sensors sampling Accelerometer, Gyroscope, Magnetometer, Light Sensor, Location, and Timestamp"),
        ("Node.js & Express REST API", "Implemented", "Express server with rate limiting, Helmet, Morgan/Winston logging, body-parser 10MB limit"),
        ("MongoDB & Mongoose Ledger", "Implemented", "Proof & VerificationResult collections with indexing, timestamping, and graceful in-memory mock fallback"),
        ("Model A: EXIF KNN Classifier", "Implemented", "13-dim feature vector, k=5 Euclidean KNN, 20 curated baseline samples (DSLRs, phones vs AI engines)"),
        ("Model B: Visual Pixel ML", "Implemented", "Pre-trained Logistic Regression weights extracting noise energy, block variance, edge density, and chromatic aberration"),
        ("Model C: ELA Analysis", "Implemented", "Sharp 90% JPEG recompression computing Mean Absolute Error (MAE) and block variance"),
        ("Decision Fusion Layer", "Implemented", "Weighted ensemble (40% KNN / 30% Visual / 30% ELA) with Physical Hardware Gate (70% EXIF override)"),
        ("Screen Defense (Capture)", "Implemented", "Magnetometer EMI jitter + Light Sensor PWM flicker co-confirmation heuristic + micro-tremor verification"),
        ("Cryptographic Sealing", "Implemented", "SHA-256 hashing, Proof ID format (AURA-XXXX-XXXX-XXXX), sharp SVG watermark overlay with QR code"),
        ("2D FFT Moiré Pattern Detector", "Future Work", "Frequency-domain Fourier peak analysis for static image screen recapture detection"),
        ("Dedicated Recapture CNN", "Future Work", "Deep learning classifier trained on recaptured LCD/OLED monitor datasets"),
        ("PRNU Camera Attribution", "Future Work", "Wavelet-based sensor noise extraction and PCE correlation for specific device matching")
    ]

    for item, stat, det in status_data:
        row = tbl_status.add_row()
        c0, c1, c2 = row.cells
        c0.width, c1.width, c2.width = col_widths
        
        bg_col = "FFFFFF" if stat == "Implemented" else "FFFBEB"
        for c in [c0, c1, c2]:
            set_cell_background(c, bg_col)
            set_cell_margins(c, top=80, bottom=80, left=100, right=100)
            
        p0 = c0.paragraphs[0]
        r0 = p0.add_run(item)
        r0.font.name = 'Calibri'; r0.font.size = Pt(9); r0.bold = True
        
        p1 = c1.paragraphs[0]
        r1 = p1.add_run(stat)
        r1.font.name = 'Calibri'; r1.font.size = Pt(8.5); r1.bold = True
        r1.font.color.rgb = RGBColor(22, 101, 52) if stat == "Implemented" else RGBColor(180, 83, 9)
        
        p2 = c2.paragraphs[0]
        r2 = p2.add_run(det)
        r2.font.name = 'Calibri'; r2.font.size = Pt(8.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # ══════════════════════════════════════════════════════════════════
    #  PART 8 — CURRENT IMPROVEMENTS & BUG FIXES
    # ══════════════════════════════════════════════════════════════════
    heading_1("8. Current Improvements & Engineering Refinements")

    paragraph(
        "During iterative testing, several critical forensic and UX edge cases were addressed:"
    )

    bullet(
        "Issue: Document photos, whiteboards, text documents, or clean macro photos have sharp edges and uniform backgrounds that confused visual CNN models, falsely flagging real photos as AI.\n"
        "Fix: Implemented the 'Physical Hardware Gate' in metadataAnalyzer.js. If physical EXIF presence is ≥ 70% (Make, Model, ISO, Shutter, F-number, Focal Length present) and no explicit AI generation tag exists, visual and ELA false-positive penalties are strictly capped at 15.0%, and KNN weight is boosted to 70%.",
        bold_prefix="1. Fixed Real Images Misclassified as AI (False Positive Reduction): "
    )

    bullet(
        "Issue: Ambient reflections on white paper or sudden hand movement could cause light sensor readings to fluctuate, triggering false screen attack alerts.\n"
        "Fix: Created a Co-Confirmation Heuristic in crypto.js requiring BOTH magnetic EMI anomaly (avg > 600µT or spread > 60µT) AND severe PWM light flicker (relative variance > 1.0 on static hold) to fail the screen defense.",
        bold_prefix="2. Co-Confirmation Heuristic for Screen Defense: "
    )

    bullet(
        "Issue: When EXIF was stripped by social media (WhatsApp, Instagram), naive models would guess 50/50 or call it AI.\n"
        "Fix: Created the dedicated UNCERTAIN (Yellow Flag) classification band with clear messaging: 'Missing physical proof or elevated synthetic signals. No Physical Proof = Not Verified.'",
        bold_prefix="3. Explicit 'Uncertain' Handling for Stripped Social Media Images: "
    )

    bullet(
        "Issue: Expo Camera on Android strips EXIF from JPEG binary buffers during resize.\n"
        "Fix: Built a dual extraction pipeline merging raw binary EXIF (via exifr) with the client-provided JSON EXIF dictionary (normalizeProvidedExif).",
        bold_prefix="4. Android Expo Camera EXIF Normalization: "
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 9 — FUTURE IMPLEMENTATION ROADMAP
    # ══════════════════════════════════════════════════════════════════
    heading_1("9. Future Implementation Roadmap")

    bullet(
        "Implement a 2D Fast Fourier Transform (FFT) module to calculate radial energy distribution and detect high-frequency spectral peaks caused by display subpixel grids.",
        bold_prefix="1. 2D FFT Spectral Moiré Detector: "
    )
    bullet(
        "Develop and train a lightweight MobileNet-based CNN classifier specifically on screen recaptures across various display types (IPS LCD, AMOLED, OLED, Retina).",
        bold_prefix="2. Dedicated Screen Recapture ML Classifier: "
    )
    bullet(
        "Integrate wavelet-based sensor noise extraction to generate camera reference fingerprints K and perform PCE cross-correlation for hardware-level source device identification.",
        bold_prefix="3. PRNU Sensor Silicon Fingerprinting: "
    )
    bullet(
        "Compile C/C++ computer vision and PRNU pipelines to WebAssembly (Wasm) or ONNX Runtime to execute deep forensic models on-device inside React Native.",
        bold_prefix="4. On-Device WebAssembly Edge Inference: "
    )
    bullet(
        "Expand the training dataset to over 50,000 images covering the newest diffusion architectures (FLUX.1, SDXL, Midjourney v6, Sora) and latest mobile camera models.",
        bold_prefix="5. Expanded Forensic Training Corpus: "
    )

    # ══════════════════════════════════════════════════════════════════
    #  PART 10 — VIVA / GUIDE QUESTIONS AND ANSWERS (CATEGORIES A–L)
    # ══════════════════════════════════════════════════════════════════
    heading_1("10. Comprehensive Viva / Guide Questions & Answers")

    heading_2("Category A: Project Basics & Objectives")
    add_qa("What is AURA?", "AURA stands for Authenticity Using Reality Analysis. It is an image forensics and verification system that determines whether a digital image is a genuine photograph captured by a physical camera or an AI-generated/tampered synthetic image.", 1)
    add_qa("What problem does AURA solve?", "Generative AI can now create photorealistic images that deceive the human eye and bypass traditional visual detectors. AURA solves this by verifying physical camera hardware evidence, optical lens characteristics, and environmental physics.", 2)
    add_qa("What is the core novelty of your project?", "Our physics-first approach and dual-engine ensemble. Instead of relying purely on visual pixels that AI is learning to fake, AURA combines 13-point physical EXIF metadata analysis, visual noise/chromatic aberration forensics, and live multi-sensor hardware telemetry (magnetometer, light PWM, accelerometer micro-tremors).", 3)
    add_qa("What are the main limitations of your current system?", "First, if an image has had its EXIF stripped by social media (e.g. WhatsApp), AURA marks it as UNCERTAIN rather than guessing. Second, static uploaded images cannot benefit from live sensor telemetry; screen recapture on uploads currently relies on visual forensics until our 2D FFT Moiré model is added.", 4)

    heading_2("Category B: Architecture & Data Flow")
    add_qa("Explain your overall architecture.", "AURA follows a 3-tier architecture: (1) Cross-platform mobile frontend built with React Native and Expo; (2) High-performance REST API backend built on Node.js and Express; (3) Persistence ledger using MongoDB with Mongoose.", 5)
    add_qa("Why did you choose a REST API over GraphQL or WebSockets?", "REST is stateless, highly cacheable, lightweight, and ideal for standard multipart and JSON base64 request-response verification cycles. Since forensic verification is a discrete request-response task, REST provides optimal simplicity and performance.", 6)
    add_qa("What happens step-by-step when an image is uploaded for verification?", "(1) Client computes SHA-256 hash and sends base64 payload to backend. (2) Backend queries MongoDB to check if a registered proof exists. (3) exifr extracts metadata. (4) Model A runs 13-dim KNN classification. (5) Model B extracts pixel noise, block variance, and chromatic aberration. (6) Model C runs ELA. (7) Ensemble fusion computes the final score and assigns the AURA Flag. (8) Verification result is recorded in the ledger and returned to the client.", 7)

    heading_2("Category C: Frontend Technologies")
    add_qa("Why React Native instead of Flutter?", "React Native allows seamless JavaScript/TypeScript sharing across frontend and Node.js backend. Furthermore, Expo's mature ecosystem provides direct, battle-tested hardware sensor and camera APIs without needing platform-specific Java/Swift bridges.", 8)
    add_qa("What is Expo's role in the frontend?", "Expo manages native build toolchains and provides essential native modules: expo-camera for capturing and QR scanning, expo-sensors for accessing the 6 physical telemetry streams, and expo-secure-store for storing persistent cryptographic device IDs.", 9)
    add_qa("How does the UI display forensic evidence to the user?", "Through two specialized cards: MLScoreCard displays an animated circular probability gauge, classification badge, and collapsible signal breakdown; EvidenceCard displays verified physical optical hardware parameters (Camera Make, Model, ISO, Shutter, F-number, Focal Length).", 10)

    heading_2("Category D: Backend Technologies")
    add_qa("Why did you choose Node.js for the backend?", "Node.js offers an asynchronous, event-driven, non-blocking I/O runtime. It decodes large base64 image buffers and executes cryptographic operations with high concurrency and low latency.", 11)
    add_qa("Why use Sharp instead of Jimp or Canvas for image processing?", "Sharp is built on the native libvips C library. It is 4x–8x faster than Jimp and uses minimal memory, which is essential for resizing 40MB photos and extracting raw pixel arrays without server out-of-memory crashes.", 12)
    add_qa("What endpoints did you implement in the backend?", "POST /api/media/generate-proof (capture proof generation), POST /api/media/verify (media verification), POST /api/media/analyze-metadata (ML metadata analysis), POST /api/verification/store (result recording), GET /api/verification/history (audit logs), and GET /health (heartbeat).", 13)

    heading_2("Category E: Database & Persistence")
    add_qa("Why MongoDB instead of a relational database like MySQL or PostgreSQL?", "Forensic telemetry and EXIF metadata vary dramatically across different camera makes and devices. MongoDB's document model handles flexible, nested JSON structures (sensor arrays, dynamic EXIF dictionaries, ML weights) natively without rigid migrations, while indexing file hashes for O(1) lookups.", 14)
    add_qa("What information do you store in the database?", "We store two collections: Proof (proofId, SHA-256 imageHash, sensorStats, deviceFingerprint, status, confidence, watermarked image) and VerificationResult (verificationId, proofId, fileHash, hashValidation match percentage, timestamp, and tamper flags).", 15)
    add_qa("How is an image linked to its database record?", "Through its SHA-256 cryptographic hash and unique Proof ID (e.g. AURA-8F9A-2B4C-71D2).", 16)

    heading_2("Category F: Security & Cryptography")
    add_qa("What is SHA-256 and why is it used?", "SHA-256 is a cryptographic hash function that produces a unique 256-bit (64-character hex) digest. It is deterministic and irreversible. We use it to seal the original image bytes; if even a single pixel is modified, the hash changes completely (avalanche effect).", 17)
    add_qa("Is SHA-256 encryption?", "No. Encryption is a two-way function where ciphertext can be decrypted back to plaintext with a key. Hashing is a one-way mathematical function that converts data into a fixed-length digest that cannot be reversed.", 18)
    add_qa("What happens if an attacker tampers with an image after capture?", "When the tampered image is verified, its newly computed SHA-256 hash will not match the stored hash in the AURA ledger. The system immediately flags it as TAMPERED (Red Flag) with a hash mismatch.", 19)

    heading_2("Category G: Image Forensics & EXIF")
    add_qa("What is EXIF and why is it valuable for authenticity?", "EXIF stands for Exchangeable Image File Format. It records physical capture parameters directly from camera firmware: Camera Make, Model, Shutter Speed, F-Number, ISO, and Focal Length. Real physical cameras always embed these hardware parameters; AI generators omit them.", 20)
    add_qa("Can EXIF metadata be faked or forged?", "Yes, software tools like ExifTool can inject fake EXIF tags. That is why AURA never relies on EXIF alone; we combine metadata analysis with pixel-level visual forensics (noise, chromatic aberration, ELA) and live sensor telemetry.", 21)
    add_qa("What happens when WhatsApp or Instagram removes EXIF metadata?", "When an image is shared via WhatsApp or Instagram, compression algorithms strip all EXIF metadata. In AURA, because physical proof is missing, the image is classified as UNCERTAIN (Yellow Flag). We adhere to: 'No Physical Proof = Not Verified.'", 22)
    add_qa("What is Chromatic Aberration in image forensics?", "Chromatic aberration is an optical distortion caused by physical glass lenses failing to focus all color wavelengths to the exact same point, creating subtle red/blue fringing at high-contrast edges. Real camera photos exhibit chromatic aberration; synthetic AI images have mathematically aligned color channels.", 23)

    heading_2("Category H: Machine Learning & Decision Logic")
    add_qa("Why did you use KNN for metadata classification?", "k-Nearest Neighbors (KNN with k=5) is simple, highly interpretable, deterministic, and extremely effective for discrete binary feature vectors (13 dimensions). In evaluation, it achieves 98%+ accuracy without heavy neural network training overhead.", 24)
    add_qa("What features go into your Visual ML model?", "Laplacian high-frequency noise energy, Block-DCT variance (GAN smoothness), Sobel edge gradient density, RGB channel correlation, HSV saturation statistics, brightness skewness, and Chromatic Aberration edge misalignment.", 25)
    add_qa("How does the Ensemble Fusion layer combine decisions?", "Standard weighting is 40% KNN + 30% Visual ML + 30% ELA. If physical EXIF presence is ≥ 70% and no explicit AI tag exists, the Physical Hardware Gate shifts weights to 70% KNN / 15% Visual / 15% ELA, capping false-positive visual penalties at 15%.", 26)
    add_qa("How does AURA avoid false positives on document or macro photos?", "Document photos have high contrast and sharp edges that can fool visual CNNs into thinking they are synthetic. The Physical Hardware Gate checks if genuine camera lens metadata (Make, Model, ISO, Shutter) is verified; if present, it overrides visual false alarms.", 27)

    heading_2("Category I: Screen Recapture")
    add_qa("What is Screen Recapture and why is it challenging?", "Screen recapture occurs when someone uses a real camera to photograph an image displayed on a monitor or laptop. Because a real camera took the second shot, the JPEG file contains valid camera EXIF, deceiving naive metadata detectors.", 28)
    add_qa("How does AURA detect screen recapture during capture mode?", "By analyzing hardware sensors: (1) Magnetometer checks for monitor electromagnetic interference (EMI); (2) Light Sensor checks for display PWM backlight flicker; (3) Accelerometer/Gyroscope verifies natural 3D hand micro-tremors versus flat 2D plane movement.", 29)
    add_qa("Why shouldn't screen recapture be classified simply as AI-generated?", "Because it is a distinct attack vector. The image content might be a real photo or document being re-photographed from a screen to forge proof. It requires dedicated screen physical defense rather than simple generative diffusion detection.", 30)

    heading_2("Category J: PRNU (Photo Response Non-Uniformity)")
    add_qa("What is PRNU in simple terms?", "PRNU is a unique physical fingerprint embedded in every digital camera sensor due to microscopic silicon manufacturing imperfections. It acts like a digital ballistic fingerprint unique to each individual camera unit.", 31)
    add_qa("Is PRNU currently implemented in AURA?", "PRNU is currently on our future research roadmap. It requires computing sensor noise residues across dozens of calibration images using wavelet transformations, which will be integrated in future edge releases.", 32)

    heading_2("Category K: Testing & Validation")
    add_qa("How did you test your system?", "We tested our pipeline against a diverse test suite: (1) Real camera photos from iPhones, Samsung Galaxy, DSLRs (Canon/Nikon), and compact cameras; (2) AI-generated images from Midjourney v5/v6, DALL-E 3, Stable Diffusion (Automatic1111/ComfyUI), Adobe Firefly, and Bing Creator; (3) Edited/tampered images; (4) Social media compressed images.", 33)
    add_qa("What happens when the model is uncertain?", "AURA assigns the UNCERTAIN classification (Yellow Flag) with a ~50% confidence score. It explicitly notifies the user that physical proof is missing or signals are ambiguous, preventing dangerous false authentications.", 34)

    heading_2("Category L: Future Scope")
    add_qa("What would you improve first in future work?", "We will implement the 2D Fast Fourier Transform (FFT) spectral Moiré detector to catch screen recaptures on uploaded static images, followed by compiling our visual models to WebAssembly for offline on-device inference.", 35)

    # ══════════════════════════════════════════════════════════════════
    #  PART 11 — TRICKY & CHALLENGING GUIDE QUESTIONS
    # ══════════════════════════════════════════════════════════════════
    heading_1("11. Tricky & Challenging Guide Questions")

    add_callout(
        "GUIDE TRICK QUESTIONS PREPARATION:\n"
        "Project guides often ask provocative questions to test whether you truly understand your system's edge cases and theoretical boundaries. Answer calmly, acknowledge limitations honestly, and explain the exact engineering logic.",
        title="🎯 VIVA DEFENSE STRATEGY",
        border_color="EF4444",
        bg_color="FEF2F2"
    )

    trick_questions = [
        ("If a real physical camera takes a picture of an AI-generated image displayed on a laptop screen, what will AURA output?",
         "In Capture Mode (inside our app), our hardware screen defense catches the monitor's electromagnetic interference (EMI) via the Magnetometer and PWM backlight flicker via the Light Sensor, failing the capture with a RED Flag. On an external upload without sensor data, the EXIF will pass, but our Visual ML model and ELA will detect synthetic noise smoothness and uniform block structures, flagging it as UNCERTAIN or AI_GENERATED. In our future roadmap, 2D FFT Moiré analysis will provide 100% static screen detection."),
        
        ("If an AI-generated image has fake EXIF metadata artificially injected into it, how will AURA detect it?",
         "While KNN metadata analysis might see the fake tags, our Visual ML Analyzer (evaluating noise energy, edge density, and chromatic aberration) and ELA Analyzer will detect that the pixel data lacks natural optical noise and lens dispersion. The mismatch between metadata and pixel physics will lower confidence or trigger an AI classification."),
        
        ("If WhatsApp removes EXIF metadata from a real camera photo, does AURA falsely call it AI?",
         "No! This is a core innovation of AURA. Instead of guessing and falsely labeling it AI, AURA classifies it as UNCERTAIN (Yellow Flag). We adhere strictly to 'No Physical Proof = Not Verified'. We inform the user that social media compression stripped the forensic evidence."),
        
        ("Can someone fool your Visual CNN by adding synthetic noise (Gaussian noise) to an AI image?",
         "Adding artificial Gaussian noise creates high noise energy, but it creates uniform noise across all color channels. Real optical sensor noise varies non-linearly with illuminance and chromatic channels. Furthermore, synthetic noise does not create true optical chromatic aberration at high-contrast edges."),
        
        ("Can AURA mathematically guarantee 100% authenticity?",
         "No system in digital forensics can claim absolute 100% mathematical proof on arbitrary images. AURA provides an evidence-based forensic assessment combining physical hardware evidence, cryptographic sealing, and pixel forensics with up to 99.7% confidence."),
        
        ("What happens if KNN says REAL (0% AI) but the Visual CNN says AI (90% AI)?",
         "This occurs with injected EXIF or AI images that copy header tags. The Ensemble Fusion engine evaluates both signals. If physical EXIF presence is high but no camera was actually used, the high visual anomaly keeps the overall score in the UNCERTAIN (Yellow) or AI (Red) range, preventing an unverified pass."),
        
        ("Why didn't you just call an existing cloud AI detection API like Hive Moderation or Sightengine?",
         "Third-party commercial APIs are black-boxes that only analyze pixels and charge recurring fees. AURA is an independent, transparent, self-hosted, edge-capable forensic architecture that leverages physical device sensors, local cryptographic sealing, and explainable ML signals."),
        
        ("What is the fundamental difference between physical capture proof and original content proof?",
         "Physical capture proof proves that a physical camera sensor recorded light in an environment at a specific time. Original content proof verifies that the scene itself was real. AURA focuses on establishing verifiable physical capture proof through environmental cryptography and sensor forensics."),
        
        ("Why is Screen Recapture treated as a separate attack vector from AI Generation?",
         "Because in screen recapture, a real physical camera with genuine lenses and EXIF is used. Classifying it simply as 'AI' ignores the physical capture aspect; classifying it as 'Real' ignores the display replay attack. It requires specific physical display detection (EMI, PWM, Moiré)."),
        
        ("What makes PRNU significantly stronger than EXIF metadata?",
         "EXIF is software metadata that can be stripped or modified in milliseconds using basic tools. PRNU is physical hardware noise embedded directly into the pixel silicon substrate during semiconductor fabrication; it cannot be removed without completely destroying the image.")
    ]

    for idx, (tq, ta) in enumerate(trick_questions, start=1):
        add_qa(tq, ta, q_num=f"T{idx}")

    # ══════════════════════════════════════════════════════════════════
    #  PART 12 — FINAL QUICK REVISION SHEET
    # ══════════════════════════════════════════════════════════════════
    heading_1("12. Final Quick Revision Sheet")

    heading_2("12.1 Top 10 Things to Remember for Viva")
    bullet("AURA stands for Authenticity Using Reality Analysis.", "1. Name: ")
    bullet("Pixels can be faked by AI, but physical hardware evidence and environmental physics cannot.", "2. Core Creed: ")
    bullet("Missing metadata (e.g. WhatsApp) leads to UNCERTAIN (Yellow Flag), never a false guess.", "3. Golden Rule: ")
    bullet("React Native (Expo) frontend + Node.js/Express backend + MongoDB/Mongoose database.", "4. Tech Stack: ")
    bullet("Light, Accelerometer, Gyroscope, Magnetometer, GPS Location, and High-Precision Clock.", "5. 6 Sensor Sources: ")
    bullet("Model A (13-dim KNN, k=5) + Model B (Visual Pixel ML) + Model C (ELA Recompression).", "6. Dual-Engine ML: ")
    bullet("SHA-256 creates an irreversible, deterministic 256-bit cryptographic digest of authentic captures.", "7. Cryptography: ")
    bullet("GREEN (Verified Authentic), RED (AI Generated / Tampered), YELLOW (Uncertain / Stripped).", "8. 3 Result Flags: ")
    bullet("Detected via Magnetometer EMI, Light PWM flicker, and 3D micro-tremor physics.", "9. Screen Defense: ")
    bullet("PRNU sensor fingerprinting and 2D FFT Moiré pattern detection are strictly FUTURE WORK.", "10. Future Scope: ")

    heading_2("12.2 15 Critical Technical Keywords")
    bullet("EXIF (Exchangeable Image File Format) — Camera firmware hardware tags.", "1. ")
    bullet("KNN (k-Nearest Neighbors) — Instance-based classification using majority voting (k=5).", "2. ")
    bullet("Laplacian Noise Energy — Metric assessing high-frequency sensor noise floors.", "3. ")
    bullet("Chromatic Aberration — Optical red/blue color fringing produced by real glass lenses.", "4. ")
    bullet("Block-DCT Variance — Measurement of 8x8 pixel homogeneity detecting GAN synthesis.", "5. ")
    bullet("ELA (Error Level Analysis) — Recompression error variance analysis (90% JPEG).", "6. ")
    bullet("SHA-256 — Cryptographic hash algorithm ensuring tamper-proof media integrity.", "7. ")
    bullet("Magnetometer EMI — Electromagnetic interference detection from digital monitor screens.", "8. ")
    bullet("PWM Flicker — Pulse Width Modulation backlight flicker in LCD/OLED displays.", "9. ")
    bullet("Handheld Micro-tremors — Natural human physiological 3D motion signatures.", "10. ")
    bullet("Physical Hardware Gate — Decision logic override prioritizing verified optical lens EXIF.", "11. ")
    bullet("PRNU (Photo Response Non-Uniformity) — Silicon sensor fabrication noise fingerprint.", "12. ")
    bullet("Moiré Patterns — Optical frequency interference fringes from screen pixel grids.", "13. ")
    bullet("2D FFT (Fast Fourier Transform) — Frequency spectrum analysis for screen grid peaks.", "14. ")
    bullet("Ensemble Fusion — Weighted multi-signal decision engine combining independent models.", "15. ")

    heading_2("12.3 One-Line Technology Explanations")
    bullet("Cross-platform mobile UI framework rendering native iOS and Android views.", "• React Native: ")
    bullet("Universal developer platform providing camera, hardware sensor, and secure storage APIs.", "• Expo: ")
    bullet("Asynchronous, event-driven JavaScript backend runtime handling high-throughput requests.", "• Node.js: ")
    bullet("Minimalist web framework routing RESTful API requests and executing middleware pipelines.", "• Express.js: ")
    bullet("Document-based NoSQL database storing structured verification reports and proof hashes.", "• MongoDB: ")
    bullet("High-speed image processing library executing fast resizing, raw buffer extraction, and watermarking.", "• Sharp: ")
    bullet("One-way cryptographic function generating unique 64-hex-character tamper-evident digests.", "• SHA-256: ")

    heading_2("12.4 Summary Statements")
    paragraph(
        "A multi-stage pipeline where an image is captured with 6-sensor environmental telemetry or uploaded, hashed with SHA-256, analyzed through a 13-dim KNN metadata model and pixel-level visual/ELA models, evaluated by a physical hardware gate, sealed in MongoDB, and displayed with an explainable forensic badge.",
        bold_prefix="Complete AURA Pipeline in One Sentence: "
    )
    paragraph(
        "Shifting media verification from easily spoofed pixel-only visual patterns to verifiable physical hardware metadata, environmental sensor physics, and cryptographic ledger sealing.",
        bold_prefix="Main Innovation in One Sentence: "
    )
    paragraph(
        "Integrating 2D Fast Fourier Transform (FFT) Moiré frequency detection for static screen recaptures and PRNU silicon noise fingerprinting for unit-level camera device attribution.",
        bold_prefix="Future Scope in One Sentence: "
    )

    output_filename = "AURA — Technology Stack, Implementation & Viva Questions.docx"
    doc.save(output_filename)
    print("SUCCESS: Document successfully created: " + output_filename)

if __name__ == '__main__':
    create_document()
