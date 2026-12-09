export type EvidenceFileKind = 'csv' | 'pdf' | 'txt' | 'xlsx' | 'json' | 'docx'

export type CsvUploadResult = {
  source_id: string
  project_id: string
  sha256: string
  processing_status: string
  candidate_claims: number
  warnings: string[]
}

export type PdfUploadResult = {
  source_id: string
  project_id?: string
  sha256?: string
  processing_status: string
  page_count: number
  pages_with_text: number
  candidate_claims?: number
  extractor?: { name: string; version: string }
  warnings: string[]
}
export type TxtUploadResult = {source_id:string;project_id:string;filename:string;sha256:string;size_bytes:number;processing_status:string;character_count:number;extractor:{name:string;version:string};warnings:string[]}
export type XlsxWorksheet = {name:string;headers:string[];duplicate_headers:string[];claim_capable:boolean;row_count:number}
export type XlsxCell = {column_index:number;header:string;coordinate:string;value:string|number|boolean|null;formula:string|null;cached_value:string|number|boolean|null;cached_value_available:boolean|null}
export type XlsxRow = {row_number:number;cells:XlsxCell[];claim_candidate:boolean}
export type XlsxPreview = {source_id:string;project_id:string;filename:string;sha256:string;worksheet:XlsxWorksheet&{rows:XlsxRow[]}}
export type XlsxUploadResult = {source_id:string;project_id:string;filename:string;sha256:string;worksheets:XlsxWorksheet[];processing_status:string;extractor:{name:string;version:string};warnings:string[]}
export type XlsxClaimResult = {source_id:string;project_id:string;worksheet:string;created_claims:number;claim_ids:string[];review_status:string;excluded_rows:Array<{row_number:number;reason:string}>}
export type JsonRecord = {pointer:string;fields:Record<string,unknown>;eligible:boolean;exclusion_reason:string|null}
export type JsonUploadResult = {source_id:string;project_id:string;filename:string;sha256:string;size_bytes?:number;record_count:number;preview_truncated:boolean;processing_status:string;extractor:{name:string;version:string};warnings:string[]}
export type JsonPreview = {source_id:string;project_id:string;filename:string;sha256:string;record_count:number;preview_truncated:boolean;records:JsonRecord[]}
export type JsonClaimResult = {source_id:string;project_id:string;created_claims:number;claim_ids:string[];review_status:string;processed_pointers:string[];excluded_records:Array<{pointer:string;reason:string}>;source_record_count:number}
export type DocxBlock = {block_index:number;kind:'paragraph'|'table_cell';locator:{kind:'docx_paragraph'|'docx_table_cell';paragraph_index?:number;table_index?:number;row_index?:number;column_index?:number;block_index:number};style:string|null;text:string}
export type DocxUploadResult = {source_id:string;project_id:string;filename:string;sha256:string;size_bytes?:number;block_count:number;preview_truncated:boolean;processing_status:string;extractor:{name:string;version:string};warnings:string[]}
export type DocxPreview = {source_id:string;project_id:string;filename:string;sha256:string;block_count:number;preview_truncated:boolean;blocks:DocxBlock[]}
export type DocxClaimInput = {entity_id:string;predicate_id:string;value:string;unit?:string;timestamp?:string;locator:DocxBlock['locator'];excerpt:string}
export type DocxClaimResult = {id:string;review_status:string;locator:DocxBlock['locator']}

export type EvidenceUploadClient = {
  uploadCsv(file: File, projectId: string, onProgress?: (percent: number) => void): Promise<CsvUploadResult>
  uploadPdf(file: File, projectId: string, onProgress?: (percent: number) => void): Promise<PdfUploadResult>
  uploadTxt(file: File, projectId: string, onProgress?: (percent:number)=>void): Promise<TxtUploadResult>
  uploadXlsx(file:File,projectId:string,onProgress?:(percent:number)=>void):Promise<XlsxUploadResult>
  uploadJson(file:File,projectId:string,onProgress?:(percent:number)=>void):Promise<JsonUploadResult>
  uploadDocx(file:File,projectId:string,onProgress?:(percent:number)=>void):Promise<DocxUploadResult>
}

const CSV_MIME_TYPES = new Set(['text/csv', 'application/csv', 'application/vnd.ms-excel'])
const PDF_MIME_TYPES = new Set(['application/pdf'])

/**
 * Determine whether an uploaded evidence file should dispatch to CSV or PDF ingestion.
 * Explicit extensions take precedence; MIME type is used only when no extension is present.
 */
export function detectEvidenceFileKind(file: Pick<File, 'name' | 'type'>): EvidenceFileKind | null {
  const name = file.name.trim().toLowerCase()
  if (name.endsWith('.csv')) return 'csv'
  if (name.endsWith('.pdf')) return 'pdf'
  if (name.endsWith('.txt')) return 'txt'
  if (name.endsWith('.xlsx')) return 'xlsx'
  if (name.endsWith('.json')) return 'json'
  if (name.endsWith('.docx')) return 'docx'
  const lastDot = name.lastIndexOf('.')
  if (lastDot > 0 && lastDot < name.length - 1) return null
  const mime = (file.type || '').split(';')[0].trim().toLowerCase()
  if (CSV_MIME_TYPES.has(mime)) return 'csv'
  if (PDF_MIME_TYPES.has(mime)) return 'pdf'
  if (mime === 'text/plain') return 'txt'
  if (mime === 'application/json') return 'json'
  if (mime === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') return 'docx'
  return null
}

/**
 * Quick client-side CSV header and row sanity check; backend validation remains authoritative.
 */
export async function validateCsvFile(file: Pick<File, 'text'>): Promise<string | null> {
  let text: string
  try {
    text = await file.text()
  } catch {
    return 'Could not read this CSV file.'
  }
  const lines = text.replace(/^\uFEFF/, '').split(/\r?\n/).filter(line => line.trim())
  const headers = (lines.shift() ?? '').split(',').map(v => v.trim().replace(/^"|"$/g, ''))
  const required = ['entity_id', 'predicate_id', 'value']
  const missing = required.filter(h => !headers.includes(h))
  if (missing.length) return `CSV is missing required headers: ${missing.join(', ')}.`
  if (!lines.length) return 'CSV has no data rows.'
  const invalid = lines.findIndex(line => {
    const cells = line.split(',')
    return required.some(h => !cells[headers.indexOf(h)]?.trim())
  })
  if (invalid >= 0) return `CSV row ${invalid + 2} is missing a required value.`
  return null
}

export type UploadOutcome =
  | { ok: true; kind: 'xlsx'; message: string; xlsx: XlsxUploadResult }
  | { ok: true; kind: 'json'; message: string; json: JsonUploadResult }
  | { ok: true; kind: 'docx'; message: string; docx: DocxUploadResult }
  | { ok: true; kind: Exclude<EvidenceFileKind, 'xlsx'|'json'|'docx'>; message: string }
  | { ok: false; message: string }

/**
 * Validate and dispatch an evidence file (CSV or PDF) through the provided upload client.
 */
export async function dispatchEvidenceUpload(
  file: File,
  projectId: string,
  client: EvidenceUploadClient,
  onStatus: (message: string) => void,
  formatError: (err: unknown) => string,
): Promise<UploadOutcome> {
  const kind = detectEvidenceFileKind(file)
  if (!kind) {
    return { ok: false, message: 'Unsupported file type. Choose a .csv, .pdf, .txt, .xlsx, .json or .docx file.' }
  }
  if (kind === 'csv') {
    const validationError = await validateCsvFile(file)
    if (validationError) return { ok: false, message: validationError }
    onStatus('Uploading CSV… 0%')
    try {
      const result = await client.uploadCsv(file, projectId, p => onStatus(`Uploading CSV… ${p}%`))
      const skipped = result.warnings.length ? ` ${result.warnings.length} input rows were skipped.` : ''
      return {
        ok: true,
        kind: 'csv',
        message: `${file.name}: ${result.candidate_claims} candidate claims uploaded. They remain pending review.${skipped}`,
      }
    } catch (err) {
      return { ok: false, message: formatError(err) }
    }
  }

  if (kind === 'txt') {
    onStatus('Uploading TXT… 0%')
    try { const result=await client.uploadTxt(file,projectId,p=>onStatus(`Uploading TXT… ${p}%`)); return {ok:true,kind:'txt',message:`${file.name}: verified UTF-8 text stored (${result.character_count} characters, SHA-256 ${result.sha256}).`} }
    catch(err){return {ok:false,message:formatError(err)}}
  }

  if(kind==='xlsx') { onStatus('Uploading XLSX… 0%');try{const result=await client.uploadXlsx(file,projectId,p=>onStatus(`Uploading XLSX… ${p}%`));return {ok:true,kind:'xlsx',xlsx:result,message:`${file.name}: workbook stored. Select a worksheet to preview its rows.`}}catch(err){return {ok:false,message:formatError(err)}} }

  if(kind==='json') { onStatus('Uploading JSON 0%');try{const result=await client.uploadJson(file,projectId,p=>onStatus(`Uploading JSON ${p}%`));return {ok:true,kind:'json',json:result,message:`${file.name}: JSON source stored with ${result.record_count} candidate record(s). Select records to preview and create pending claims.`}}catch(err){return {ok:false,message:formatError(err)}} }

  if(kind==='docx') { onStatus('Uploading DOCX 0%');try{const result=await client.uploadDocx(file,projectId,p=>onStatus(`Uploading DOCX ${p}%`));return {ok:true,kind:'docx',docx:result,message:`${file.name}: Word source stored with ${result.block_count} reviewable paragraph/table block(s). Select a block to author a pending claim.`}}catch(err){return {ok:false,message:formatError(err)}} }

  onStatus('Uploading PDF… 0%')
  try {
    const result = await client.uploadPdf(file, projectId, p => onStatus(`Uploading PDF… ${p}%`))
    const warnings = result.warnings.length ? ` ${result.warnings.join(' ')}` : ''
    return {
      ok: true,
      kind: 'pdf',
      message: `${file.name}: PDF stored (${result.processing_status}). ${result.pages_with_text} of ${result.page_count} pages contain extractable text. No claims were created.${warnings}`,
    }
  } catch (err) {
    return { ok: false, message: formatError(err) }
  }
}
