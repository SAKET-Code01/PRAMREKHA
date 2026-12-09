export type TextSelection = { excerpt:string; start_offset:number; end_offset:number }

/** Resolve a selection only when the exact passage has one unambiguous source location. */
export function locateTextSelection(sourceText:string,excerpt:string):TextSelection|null {
  if(!excerpt)return null
  const start_offset=sourceText.indexOf(excerpt)
  if(start_offset<0||sourceText.indexOf(excerpt,start_offset+1)>=0)return null
  return {excerpt,start_offset,end_offset:start_offset+excerpt.length}
}
