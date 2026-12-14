// A form's note: its tone's mark and word, its title, its sentences with their mathematics, a list, a detail
// folded one click away, and the actions it offers, such as a change's *Undo* or a link to a field.

import type { Note } from "../workbench-api";
import { Actions } from "./Form";
import { Sentence } from "./Math";

const TONES: Record<Note["tone"], { glyph: string; word: string }> = {
  info: { glyph: "ⓘ", word: "Note" },
  ok: { glyph: "✓", word: "Passed" },
  warning: { glyph: "▲", word: "Warning" },
  error: { glyph: "✕", word: "Error" },
};

/** One note of a form's section, drawn above its fields. */
export function FormNoteView({ note }: { note: Note }) {
  const tone = TONES[note.tone] ?? TONES.info;
  return (
    <div className="np-FormNote" data-note={note.id} data-tone={note.tone}>
      <span className="np-FormNoteMark" aria-hidden="true">
        {tone.glyph}
      </span>
      <div className="np-FormNoteBody">
        <p className="np-FormNoteTitle">
          <span className="sr-only">{tone.word}: </span>
          {note.title && <Sentence text={note.title} />}
        </p>
        {note.lines.map((line, index) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: a note's sentences are its own, in their order
          <p key={index} className="np-FormNoteLine">
            <Sentence text={line} terms={note.terms} />
          </p>
        ))}
        {note.list && note.list.length > 0 && (
          <ul className="np-FormNoteList">
            {note.list.map((each, index) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: a note's list is its own, in its order
              <li key={index}>
                <Sentence text={each} />
              </li>
            ))}
          </ul>
        )}
        {note.detail && note.detail.length > 0 && (
          <details className="np-FormNoteDetail">
            <summary>Details</summary>
            {note.detail.map((line, index) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: a note's detail is its own, in its order
              <p key={index} className="np-FormNoteLine">
                {line}
              </p>
            ))}
          </details>
        )}
        <Actions actions={note.actions ?? []} label={note.title} />
      </div>
    </div>
  );
}
