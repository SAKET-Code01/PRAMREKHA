import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { detectEvidenceFileKind, dispatchEvidenceUpload, validateCsvFile, type EvidenceUploadClient } from '../src/data/upload.ts'

test('detectEvidenceFileKind accepts CSV and PDF and rejects unsupported types', () => {
  assert.equal(detectEvidenceFileKind({ name: 'readings.csv', type: 'text/csv' }), 'csv')
  assert.equal(detectEvidenceFileKind({ name: 'READINGS.CSV', type: '' }), 'csv')
  assert.equal(detectEvidenceFileKind({ name: 'inspection.pdf', type: 'application/pdf' }), 'pdf')
  assert.equal(detectEvidenceFileKind({ name: 'REPORT.PDF', type: 'application/octet-stream' }), 'pdf')
  assert.equal(detectEvidenceFileKind({ name: 'unnamed', type: 'application/pdf' }), 'pdf')
  assert.equal(detectEvidenceFileKind({ name: 'unnamed', type: 'text/csv; charset=utf-8' }), 'csv')
  assert.equal(detectEvidenceFileKind({ name: 'notes.txt', type: 'text/csv' }), 'txt')
  assert.equal(detectEvidenceFileKind({ name: 'instrument.xlsx', type: '' }), 'xlsx')
  assert.equal(detectEvidenceFileKind({ name: 'telemetry.json', type: 'application/json' }), 'json')
  assert.equal(detectEvidenceFileKind({ name: 'inspection.docx', type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' }), 'docx')
  assert.equal(detectEvidenceFileKind({ name: 'diagram.png', type: 'image/png' }), null)
  assert.equal(detectEvidenceFileKind({ name: 'unnamed', type: 'image/png' }), null)
})

test('validateCsvFile checks required headers and values', async () => {
  assert.equal(
    await validateCsvFile(new File(['entity_id,predicate_id,value\nP-1,industrial:temperature,42\n'], 'ok.csv', { type: 'text/csv' })),
    null,
  )
  assert.match(
    (await validateCsvFile(new File(['entity_id,value\nP-1,42\n'], 'bad.csv', { type: 'text/csv' }))) ?? '',
    /missing required headers: predicate_id/i,
  )
  assert.match(
    (await validateCsvFile(new File(['entity_id,predicate_id,value\n'], 'empty.csv', { type: 'text/csv' }))) ?? '',
    /no data rows/i,
  )
})

test('dispatchEvidenceUpload dispatches CSV and PDF cleanly and rejects unsupported files', async () => {
  const calls: string[] = []
  const statuses: string[] = []
  const client: EvidenceUploadClient = {
    async uploadCsv(file, projectId, onProgress) {
      calls.push(`csv:${projectId}:${file.name}`)
      onProgress?.(100)
      return {
        source_id: 'src-csv',
        project_id: projectId,
        sha256: 'abc',
        processing_status: 'succeeded',
        candidate_claims: 2,
        warnings: [],
      }
    },
    async uploadPdf(file, projectId, onProgress) {
      calls.push(`pdf:${projectId}:${file.name}`)
      onProgress?.(50)
      onProgress?.(100)
      return {
        source_id: 'src-pdf',
        project_id: projectId,
        sha256: 'def',
        processing_status: 'partial',
        page_count: 2,
        pages_with_text: 1,
        candidate_claims: 0,
        warnings: ['Page 2 has no extractable text; OCR is not available.'],
      }
    },
    async uploadTxt(file, projectId, onProgress) {
      calls.push(`txt:${projectId}:${file.name}`)
      onProgress?.(100)
      return { source_id: 'src-txt', project_id: projectId, filename: file.name, sha256: '123', size_bytes: 10, processing_status: 'succeeded', character_count: 10, extractor: { name: 'utf-8-decoder', version: '1' }, warnings: [] }
    },
    async uploadXlsx(file, projectId) { calls.push(`xlsx:${projectId}:${file.name}`); return {source_id:'src-xlsx',project_id:projectId,filename:file.name,sha256:'456',worksheets:[{name:'Readings',headers:['entity_id','predicate_id','value'],duplicate_headers:[],claim_capable:true,row_count:1}],processing_status:'succeeded',extractor:{name:'openpyxl',version:'runtime'},warnings:[]} },
    async uploadJson(file, projectId) { calls.push(`json:${projectId}:${file.name}`); return {source_id:'src-json',project_id:projectId,filename:file.name,sha256:'789',size_bytes:12,record_count:2,preview_truncated:false,processing_status:'succeeded',extractor:{name:'python-json',version:'runtime'},warnings:[]} },
    async uploadDocx(file, projectId) { calls.push(`docx:${projectId}:${file.name}`); return {source_id:'src-docx',project_id:projectId,filename:file.name,sha256:'docxhash',size_bytes:100,block_count:3,preview_truncated:false,processing_status:'succeeded',extractor:{name:'python-docx',version:'runtime'},warnings:[]} },
  }

  const csvFile = new File(['entity_id,predicate_id,value\nP-1,industrial:temperature,20\n'], 'readings.csv', { type: 'text/csv' })
  const csvOutcome = await dispatchEvidenceUpload(csvFile, 'proj-1', client, msg => statuses.push(msg), String)
  assert.equal(csvOutcome.ok, true)
  if (csvOutcome.ok) {
    assert.equal(csvOutcome.kind, 'csv')
    assert.match(csvOutcome.message, /2 candidate claims uploaded/i)
  }

  const pdfFile = new File(['%PDF-1.4\n'], 'qa001-provenance.pdf', { type: 'application/pdf' })
  const pdfOutcome = await dispatchEvidenceUpload(pdfFile, 'proj-1', client, msg => statuses.push(msg), String)
  assert.equal(pdfOutcome.ok, true)
  if (pdfOutcome.ok) {
    assert.equal(pdfOutcome.kind, 'pdf')
    assert.match(pdfOutcome.message, /1 of 2 pages contain extractable text/i)
    assert.match(pdfOutcome.message, /No claims were created/i)
    assert.match(pdfOutcome.message, /OCR is not available/i)
  }

  const xlsxFile = new File(['workbook'], 'readings.xlsx', {type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'})
  const xlsxOutcome = await dispatchEvidenceUpload(xlsxFile, 'proj-1', client, msg => statuses.push(msg), String)
  assert.equal(xlsxOutcome.ok, true)
  if (xlsxOutcome.ok) { assert.equal(xlsxOutcome.kind, 'xlsx'); assert.equal(xlsxOutcome.xlsx.worksheets[0].name, 'Readings'); assert.match(xlsxOutcome.message, /select a worksheet/i) }

  const jsonFile = new File(['{"records":[]}'], 'readings.json', {type:'application/json'})
  const jsonOutcome = await dispatchEvidenceUpload(jsonFile, 'proj-1', client, msg => statuses.push(msg), String)
  assert.equal(jsonOutcome.ok, true)
  if (jsonOutcome.ok) { assert.equal(jsonOutcome.kind, 'json'); assert.equal(jsonOutcome.json.record_count, 2); assert.match(jsonOutcome.message, /select records/i) }

  const docxFile = new File(['word package'], 'inspection.docx', {type:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'})
  const docxOutcome = await dispatchEvidenceUpload(docxFile, 'proj-1', client, msg => statuses.push(msg), String)
  assert.equal(docxOutcome.ok, true)
  if (docxOutcome.ok) { assert.equal(docxOutcome.kind, 'docx'); assert.equal(docxOutcome.docx.block_count, 3); assert.match(docxOutcome.message, /paragraph\/table block/i) }

  const txtFile = new File(['some evidence'], 'evidence.txt', { type: 'text/plain' })
  const txtOutcome = await dispatchEvidenceUpload(txtFile, 'proj-1', client, msg => statuses.push(msg), String)
  assert.equal(txtOutcome.ok, true)
  if (txtOutcome.ok) assert.match(txtOutcome.message, /verified UTF-8 text stored/i)
  assert.deepEqual(calls, ['csv:proj-1:readings.csv', 'pdf:proj-1:qa001-provenance.pdf', 'xlsx:proj-1:readings.xlsx', 'json:proj-1:readings.json', 'docx:proj-1:inspection.docx', 'txt:proj-1:evidence.txt'])
  assert.ok(statuses.some(status => status.startsWith('Uploading CSV')))
  assert.ok(statuses.some(status => status.startsWith('Uploading PDF') && status.endsWith('50%')))
})

test('dispatchEvidenceUpload surfaces PDF backend errors without claiming success', async () => {
  const client: EvidenceUploadClient = {
    async uploadCsv() { throw new Error('unexpected') },
    async uploadPdf() { throw new Error('PDF_ENCRYPTED: Password-protected PDFs are unsupported.') },
    async uploadTxt() { throw new Error('unexpected') },
    async uploadXlsx() { throw new Error('XLSX_INVALID: Workbook is invalid or unreadable.') },
  }
  const pdfFile = new File(['%PDF-1.4\n'], 'locked.pdf', { type: 'application/pdf' })
  const outcome = await dispatchEvidenceUpload(pdfFile, 'proj-1', client, () => {}, err => (err instanceof Error ? err.message : 'fail'))
  assert.deepEqual(outcome, { ok: false, message: 'PDF_ENCRYPTED: Password-protected PDFs are unsupported.' })
})

test('Workspace and Sources file pickers accept supported document uploads', () => {
  const appSource = readFileSync(new URL('../src/App.tsx', import.meta.url), 'utf8')
  const acceptMatches = appSource.match(/accept="[^"]*"/g) ?? []
  assert.equal(acceptMatches.length, 3)
  for (const attr of acceptMatches.slice(0, 2)) {
    assert.match(attr, /\.csv/)
    assert.match(attr, /\.pdf/)
    assert.match(attr, /text\/csv/)
    assert.match(attr, /application\/pdf/)
    assert.match(attr, /\.txt/)
    assert.match(attr, /text\/plain/)
    assert.match(attr, /\.xlsx/)
    assert.match(attr, /\.json/)
    assert.match(attr, /\.docx/)
    assert.match(attr, /spreadsheetml\.sheet/)
  }
  assert.match(acceptMatches[2], /image\/png,image\/jpeg,image\/webp/)
})



test('Sources workflow wires worksheet preview, claim creation, generated claims, and errors to real APIs', () => {
  const source = readFileSync(new URL('../src/App.tsx', import.meta.url), 'utf8')
  assert.match(source, /adapter\.readXlsxSource\(xlsxWorkbook\.source_id,name\)/)
  assert.match(source, /adapter\.createXlsxClaims\(xlsxWorkbook\.source_id,xlsxPreview\.worksheet\.name\)/)
  assert.match(source, /Select worksheet/)
  assert.match(source, /Loading worksheet/)
  assert.match(source, /role="alert" className="notice error"/)
  assert.match(source, /disabled=\{busy\|\|!xlsxPreview\.worksheet\.claim_capable\}/)
  assert.match(source, /Create claims from/)
  assert.match(source, /\{xlsxClaimResult\.created_claims\} claim\(s\) created/)
  assert.match(source, /xlsxClaimResult\.claim_ids\.includes\(claim\.id\)/)
  assert.match(source, /Open Review Queue/)
  assert.match(source, /XlsxClaimSource/)
  assert.match(source, /sourceClaim&&sourceClaim\.locator\?\.kind!=='txt_text_span'&&sourceClaim\.locator\?\.kind!=='xlsx_cell'&&sourceClaim\.locator\?\.kind!=='json_pointer'&&sourceClaim\.locator\?\.kind!=='docx_paragraph'&&sourceClaim\.locator\?\.kind!=='docx_table_cell'&&<CsvClaimSource/)
  assert.match(source, /adapter\.readJsonSource\(outcome\.json\.source_id\)/)
  assert.match(source, /adapter\.createJsonClaims\(jsonSource\.source_id,jsonSelected\)/)
  assert.match(source, /Select JSON record/)
  assert.match(source, /Open Review Queue/)
  assert.match(source, /JsonClaimSource/)
  assert.match(source, /adapter\.readDocxSource\(outcome\.docx\.source_id\)/)
  assert.match(source, /adapter\.createDocxClaim\(docxSource\.source_id,input\)/)
  assert.match(source, /Create a reviewable claim from this selected block/)
  assert.match(source, /DocxClaimSource/)
})
