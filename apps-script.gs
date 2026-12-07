// รับคำตอบ RSVP จากเว็บงานแต่ง Lee & Praew เข้า Google Sheet
// วิธีใช้: เปิด Google Sheet > ส่วนขยาย (Extensions) > Apps Script > ลบโค้ดเดิมทั้งหมด แล้ววางโค้ดนี้
// จากนั้น ทำให้ใช้งานได้ (Deploy) > การทำให้ใช้งานได้รายการใหม่ (New deployment) > ประเภท: เว็บแอป (Web app)
//   เรียกใช้ในฐานะ (Execute as): ฉัน (Me)   |   ผู้ที่มีสิทธิ์เข้าถึง (Who has access): ทุกคน (Anyone)
// คัดลอกลิงก์เว็บแอปที่ลงท้ายด้วย /exec ไปใส่ในหน้าแอดมิน > ข้อมูลงาน > "ลิงก์รับคำตอบ RSVP"

const SHEET_NAME = 'RSVP';
const HEADERS = ['เวลาที่ตอบ', 'ชื่อ', 'การตอบรับ', 'มาร่วมงานช่วง', 'จำนวนคน', 'คำอวยพร'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(20000); // กันคำตอบที่ส่งเข้ามาพร้อมกันทับแถวกัน
  try {
    const d = JSON.parse(e.postData.contents);
    const sh = getSheet_();
    sh.appendRow([
      new Date(),
      clean_(d.name),
      clean_(d.attending),
      clean_(d.event),
      Number(d.guests) || 0,
      clean_(d.message)
    ]);
    return ContentService.createTextOutput('ok');
  } finally {
    lock.releaseLock();
  }
}

// เปิดลิงก์ /exec ในเบราว์เซอร์เพื่อเช็กว่าเชื่อมสำเร็จ จะขึ้นคำว่า "RSVP พร้อมรับคำตอบ"
function doGet() {
  getSheet_();
  return ContentService.createTextOutput('RSVP พร้อมรับคำตอบ');
}

function getSheet_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEADERS);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold').setBackground('#eef0e4');
    sh.setFrozenRows(1);
    sh.getRange('A:A').setNumberFormat('d/m/yyyy HH:mm');
    sh.setColumnWidth(1, 140); sh.setColumnWidth(2, 180); sh.setColumnWidth(4, 190); sh.setColumnWidth(6, 320);
  }
  return sh;
}

// กันข้อความที่ขึ้นต้นด้วย = + - @ ไม่ให้ชีตตีความเป็นสูตร
function clean_(v) {
  const s = String(v == null ? '' : v).slice(0, 2000);
  return /^[=+\-@]/.test(s) ? "'" + s : s;
}
