import type { Assessment, Claim, EntitySummary, Ontology, Project, Source, WorkspaceData } from './types'
import type { CsvUploadResult, DocxClaimInput, DocxClaimResult, DocxPreview, DocxUploadResult, JsonClaimResult, JsonPreview, JsonUploadResult, PdfUploadResult, TxtUploadResult, XlsxClaimResult, XlsxPreview, XlsxUploadResult } from './upload'

export interface WorkspaceAdapter {
  getWorkspace(projectId?: string | null, entityId?: string | null): Promise<WorkspaceData>
  createProject(input: {name:string;description?:string}):Promise<Project>
  createEntity(input: {project_id:string;type_id:string;label:string;identifier:string;description?:string}):Promise<EntitySummary>
  getOntology():Promise<Ontology>
  evaluatePair(claimIds: string[]): Promise<Assessment>
  uploadCsv(file: File, projectId: string, onProgress?: (percent:number)=>void): Promise<CsvUploadResult>
  uploadPdf(file: File, projectId: string, onProgress?: (percent:number)=>void): Promise<PdfUploadResult>
  uploadTxt(file:File,projectId:string,onProgress?:(percent:number)=>void):Promise<TxtUploadResult>
  uploadXlsx(file:File,projectId:string,onProgress?:(percent:number)=>void):Promise<XlsxUploadResult>
  uploadJson(file:File,projectId:string,onProgress?:(percent:number)=>void):Promise<JsonUploadResult>
  uploadDocx(file:File,projectId:string,onProgress?:(percent:number)=>void):Promise<DocxUploadResult>
  uploadImage(file:File,projectId:string):Promise<{source_id:string;sha256:string;processing_status:string}>
  readXlsxSource(sourceId:string,worksheet:string):Promise<XlsxPreview>
  createXlsxClaims(sourceId:string,worksheet:string):Promise<XlsxClaimResult>
  readJsonSource(sourceId:string):Promise<JsonPreview>
  createJsonClaims(sourceId:string,recordPointers:string[]):Promise<JsonClaimResult>
  readDocxSource(sourceId:string):Promise<DocxPreview>
  createDocxClaim(sourceId:string,input:DocxClaimInput):Promise<DocxClaimResult>
  reviewClaim(claimId: string, action: 'confirm'|'reject'|'defer'): Promise<void>
  aiExtractSource(sourceId:string):Promise<{candidate_count:number;provider:string;model:string;processing_status:string}>
  downloadContent(sourceId: string): Promise<Blob>
  listPdfPages(sourceId:string):Promise<PdfPage[]>
  readPdfPage(sourceId:string,pageNumber:number):Promise<PdfPageText>
  createPdfEvidenceClaim(sourceId:string,input:{project_id:string;entity_id:string;predicate_id:string;value:string;unit?:string;timestamp?:string;page_number:number;excerpt:string;start_offset:number;end_offset:number}):Promise<{id:string;review_status:string}>
  readCsvSource(sourceId:string):Promise<CsvSourcePreview>
  readTextSource(sourceId:string):Promise<TextSource>
  createTextEvidenceClaim(sourceId:string,input:TextClaimInput):Promise<{id:string;review_status:string}>
}
export type TextSource={source_id:string;project_id:string;filename:string;sha256:string;text:string;character_count:number;verification_status:string;extractor:{name:string;version:string}}
export type TextClaimInput={project_id:string;entity_id:string;predicate_id:string;value:string;unit?:string;timestamp?:string;excerpt:string;start_offset:number;end_offset:number}
export type CsvSourcePreview={source_id:string;filename:string;sha256:string;headers:string[];rows:Array<{row_number:number;values:string[]}>}
export type PdfPage={source_id:string;page_number:number;locator:{kind:string;source_id:string;page_number:number};extraction_status:string;character_count:number;extractor:{name:string;version:string};ocr_confidence_mean?:number|null;confidence_note?:string|null}
export type PdfPageText=PdfPage&{text:string;filename?:string;sha256?:string}

const base = () => (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
export class ApiError extends Error {
  constructor(message:string,readonly status:number,readonly code?:string){super(message);this.name='ApiError'}
}
function parseApiError(body: unknown, fallbackMessage: string): { message: string; code?: string } {
  if (!body || typeof body !== 'object') return { message: fallbackMessage }
  const record = body as { detail?: unknown; message?: string }
  const detail = record.detail
  if (detail && typeof detail === 'object' && !Array.isArray(detail)) {
    const coded = detail as { code?: string; message?: string }
    return { code: coded.code, message: coded.message ?? record.message ?? fallbackMessage }
  }
  if (Array.isArray(detail)) {
    const message = detail
      .map((item: { loc?: unknown[]; msg?: string }) => `${Array.isArray(item.loc) ? `${String(item.loc.at(-1))}: ` : ''}${item.msg ?? 'Invalid value'}`)
      .join(' · ')
    return { message: message || fallbackMessage }
  }
  return { message: record.message ?? fallbackMessage }
}
async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const headers = new Headers(init?.headers)
  const response = await fetch(`${base()}/api/v1${path}`, { ...init, headers })
  if (!response.ok) {
    let message = `API ${path} failed (${response.status})`
    let code: string | undefined
    try {
      const parsed = parseApiError(await response.json(), message)
      message = parsed.message
      code = parsed.code
    } catch { /* retain safe status message */ }
    throw new ApiError(message,response.status,code)
  }
  return response.json() as Promise<T>
}
function uploadFormWithProgress<T>(path: string, file: File, label: string, onProgress?: (percent: number) => void): Promise<T> {
  const form = new FormData()
  form.append('file', file)
  if (!onProgress) return api<T>(path, { method: 'POST', body: form })
  return new Promise((resolve, reject) => {
    const request = new XMLHttpRequest()
    request.open('POST', `${base()}/api/v1${path}`)
    request.upload.onprogress = e => {
      if (e.lengthComputable && e.total > 0) onProgress(Math.round((e.loaded / e.total) * 100))
    }
    request.onerror = () => reject(new Error(`Network error while uploading ${label}.`))
    request.onload = () => {
      let body: unknown = {}
      try { body = JSON.parse(request.responseText) } catch { body = {} }
      if (request.status < 200 || request.status >= 300) {
        const parsed = parseApiError(body, `${label} upload failed (${request.status})`)
        reject(new ApiError(parsed.message, request.status, parsed.code))
        return
      }
      resolve(body as T)
    }
    request.send(form)
  })
}

export const apiAdapter: WorkspaceAdapter = {
  async getWorkspace(requestedProjectId, requestedEntityId) {
    const allProjects = await api<Project[]>('/projects')
    const projects = allProjects.filter(p=>p.data_origin!=='synthetic_fixture')
    const projectId = requestedProjectId && projects.some(p=>p.id===requestedProjectId) ? requestedProjectId : null
    if (!projectId) {
      const [capabilities,ontology]=await Promise.all([api<WorkspaceData['capabilities']>('/capabilities'),api<Ontology>('/ontology')])
      return { projects, entities: [], entity: null, projectId: null, sources: [], claims: [], assessments: [], assessment: null, capabilities, ontology }
    }

    const [entities, sources, rawClaims, assessments, capabilities, ontology] = await Promise.all([
      api<EntitySummary[]>(`/entities?project_id=${encodeURIComponent(projectId)}`),
      api<Source[]>(`/projects/${encodeURIComponent(projectId)}/sources`).then(rows=>rows.filter(s=>s.data_origin!=='synthetic_fixture')),
      api<Array<{ id:string; entity_id:string|null; source_id:string|null; predicate_id:string; value_raw:string; unit_raw:string|null; valid_time:string|null; locator_kind:string; locator_json:string; claim_origin:string; review_status:string }>>(`/claims?project_id=${encodeURIComponent(projectId)}`),
      api<Assessment[]>('/assessments'),
      api<WorkspaceData['capabilities']>('/capabilities'),
      api<Ontology>('/ontology'),
    ])
    const entity = entities.find(e=>e.id===requestedEntityId) ?? null
    const visibleSourceIds=new Set(sources.map(s=>s.id))
    const claims: Claim[] = rawClaims.filter(c=>visibleSourceIds.has(c.source_id??'')).map(c=>{
      let locator: Claim['locator']
      try { locator=JSON.parse(c.locator_json) } catch { locator={kind:c.locator_kind} }
      return { id:c.id, subject_entity_id:c.entity_id, subject_mention:null, predicate_id:c.predicate_id, value:c.value_raw, unit:c.unit_raw??undefined, claim_origin:c.claim_origin, source_id:c.source_id, locator, valid_time:c.valid_time?{original_time_text:c.valid_time,precision:'unknown',clock_quality:'unknown'}:null, status:c.review_status }
    })
    const entityAssessments=assessments.filter(a=>a.claim_ids.some(id=>claims.some(c=>c.id===id)))
    return { projects, entities, entity: entity ? {id:entity.id,project_id:entity.project_id,label:entity.label,type:entity.type_id,description:entity.description}:null, projectId, projectName:projects.find(p=>p.id===projectId)?.name, sources, claims, assessments:entityAssessments, assessment:entityAssessments[0]??null, capabilities, ontology }
  },
  createProject(input){return api('/projects',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(input)})},
  createEntity(input){return api('/entities',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(input)})},
  getOntology(){return api('/ontology')},
  async evaluatePair(claimIds) {
    if (claimIds.length!==2) throw new Error('Select two claims to evaluate.')
    return api('/assessments/evaluate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({claim_ids:claimIds})})
  },
  uploadCsv(file,projectId,onProgress) {
    return uploadFormWithProgress(`/projects/${encodeURIComponent(projectId)}/sources/upload-csv`,file,'CSV',onProgress)
  },
  uploadPdf(file,projectId,onProgress) {
    return uploadFormWithProgress(`/projects/${encodeURIComponent(projectId)}/sources/upload-pdf`,file,'PDF',onProgress)
  },
  uploadTxt(file,projectId,onProgress){return uploadFormWithProgress(`/projects/${encodeURIComponent(projectId)}/sources/upload-txt`,file,'TXT',onProgress)},
  uploadXlsx(file,projectId,onProgress){return uploadFormWithProgress(`/projects/${encodeURIComponent(projectId)}/sources/upload-xlsx`,file,'XLSX',onProgress)},
  uploadJson(file,projectId,onProgress){return uploadFormWithProgress(`/projects/${encodeURIComponent(projectId)}/sources/upload-json`,file,'JSON',onProgress)},
  uploadDocx(file,projectId,onProgress){return uploadFormWithProgress(`/projects/${encodeURIComponent(projectId)}/sources/upload-docx`,file,'DOCX',onProgress)},
  uploadImage(file,projectId){const form=new FormData();form.append('file',file);return api(`/projects/${encodeURIComponent(projectId)}/sources/upload-image`,{method:'POST',body:form})},
  readXlsxSource(sourceId,worksheet){return api(`/sources/${encodeURIComponent(sourceId)}/xlsx-preview?worksheet=${encodeURIComponent(worksheet)}`)},
  createXlsxClaims(sourceId,worksheet){return api(`/sources/${encodeURIComponent(sourceId)}/xlsx-claims`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({worksheet})})},
  readJsonSource(sourceId){return api(`/sources/${encodeURIComponent(sourceId)}/json-preview`)},
  createJsonClaims(sourceId,recordPointers){return api(`/sources/${encodeURIComponent(sourceId)}/json-claims`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({record_pointers:recordPointers})})},
  readDocxSource(sourceId){return api(`/sources/${encodeURIComponent(sourceId)}/docx-preview`)},
  createDocxClaim(sourceId,input){return api(`/sources/${encodeURIComponent(sourceId)}/docx-claims`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(input)})},
  async reviewClaim(claimId,action) {
    await api(`/claims/${encodeURIComponent(claimId)}/reviews`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action})})
  },
  aiExtractSource(sourceId){return api(`/sources/${encodeURIComponent(sourceId)}/ai-extract?external_processing_confirmed=true`,{method:'POST'})},
  async downloadContent(sourceId) { const response=await fetch(`${base()}/api/v1/sources/${encodeURIComponent(sourceId)}/content`); if(!response.ok) throw new ApiError('Could not download source content.',response.status); return response.blob() },
  listPdfPages(sourceId){return api(`/sources/${encodeURIComponent(sourceId)}/pages`)},
  readPdfPage(sourceId,pageNumber){return api(`/sources/${encodeURIComponent(sourceId)}/pages/${pageNumber}`)},
  createPdfEvidenceClaim(sourceId,input){return api(`/sources/${encodeURIComponent(sourceId)}/evidence-claims`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(input)})},
  readCsvSource(sourceId){return api(`/sources/${encodeURIComponent(sourceId)}/csv-preview`)},
  readTextSource(sourceId){return api(`/sources/${encodeURIComponent(sourceId)}/text`)},
  createTextEvidenceClaim(sourceId,input){return api(`/sources/${encodeURIComponent(sourceId)}/text-claims`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(input)})},
}

export const adapter = apiAdapter
