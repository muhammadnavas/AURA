const fs = require('fs');
const path = require('path');
const { detectDisplayReplay } = require('./utils/crypto'); // Adjust if crypto.js exports differently

// Check if detectDisplayReplay is correctly exported
if (typeof detectDisplayReplay !== 'function') {
  console.error("Error: detectDisplayReplay is not exported from utils/crypto.js or path is incorrect.");
  process.exit(1);
}

async function runDiagnostic(dirPath) {
  if (!fs.existsSync(dirPath)) {
    console.error(`Directory not found: ${dirPath}`);
    process.exit(1);
  }

  const files = fs.readdirSync(dirPath).filter(f => /\.(jpg|jpeg|png|webp)$/i.test(f));
  if (files.length === 0) {
    console.log("No images found in the specified directory.");
    return;
  }

  console.log(`Found ${files.length} images. Running diagnostics...\n`);
  
  // Header
  const header = 
    "File".padEnd(30) + " | " + 
    "256px Energy".padEnd(14) + " | " + 
    "1024px Energy".padEnd(15) + " | " + 
    "256px Disp".padEnd(12) + " | " + 
    "1024px Disp";
  
  console.log(header);
  console.log("-".repeat(header.length));

  for (const file of files) {
    const filePath = path.join(dirPath, file);
    const buffer = fs.readFileSync(filePath);
    
    try {
      const result = await detectDisplayReplay(buffer);
      if (result.debugHiRes) {
        console.log(
          file.padEnd(30) + " | " +
          String(result.hfEnergyScore).padEnd(14) + " | " +
          String(result.debugHiRes.hfEnergyScore).padEnd(15) + " | " +
          String(result.avgChromaticDispersion).padEnd(12) + " | " +
          String(result.debugHiRes.avgChromaticDispersion)
        );
      } else {
        console.log(`${file.padEnd(30)} | Error or missing debug info`);
      }
    } catch (e) {
      console.log(`${file.padEnd(30)} | Error: ${e.message}`);
    }
  }
}

const targetDir = process.argv[2];
if (!targetDir) {
  console.log("Usage: node test_resolution_diagnostic.js <path_to_image_folder>");
  process.exit(1);
}

runDiagnostic(targetDir);
