// A form's note: its tone's mark and word, its title, its sentences with their mathematics, a list, a detail
// folded one click away, and the actions it offers, such as a change's *Undo* or a link to a field.

import type { Note } from "../workbench-api";
import { Actions } from "./FormAction";
import { Sentence } from "./Math";

const TONES: Record<Note["tone"], { glyph: string; word: string }> = {
  info: { glyph: "ⓘ", word: "Note" },
  ok: { glyph: "✓", word: "Passed" },
  warning: { glyph: "▲", word: "Warning" },
  error: { glyph: "✕", word: "Error" },
};

/**
 * One note of a form's section, drawn above its fields. Given `shown`, as in the properties pane's footer, the note
 * shows that many of its sentences and folds the rest, with its list, under *Details*.
 */
export function FormNoteView({ note, shown }: { note: Note; shown?: number }) {
  const tone = TONES[note.tone] ?? TONES.info;
  const lines = shown === undefined ? note.lines : note.lines.slice(0, shown);
  const more = shown === undefined ? [] : note.lines.slice(shown);
  const list = shown === undefined ? note.list : undefined;
  const folded = shown === undefined ? [] : (note.list ?? []);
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
        {lines.map((line, index) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: a note's sentences are its own, in their order
          <p key={index} className="np-FormNoteLine">
            <Sentence text={line} terms={note.terms} />
          </p>
        ))}
        {list && list.length > 0 && (
          <ul className="np-FormNoteList">
            {list.map((each, index) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: a note's list is its own, in its order
              <li key={index}>
                <Sentence text={each} />
              </li>
            ))}
          </ul>
        )}
        {(more.length > 0 || folded.length > 0 || (note.detail?.length ?? 0) > 0) && (
          <details className="np-FormNoteDetail">
            <summary>Details</summary>
            {more.map((line, index) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: a note's sentences are its own, in their order
              <p key={`more-${index}`} className="np-FormNoteLine">
                <Sentence text={line} terms={note.terms} />
              </p>
            ))}
            {folded.length > 0 && (
              <ul className="np-FormNoteList">
                {folded.map((each, index) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: a note's list is its own, in its order
                  <li key={index}>
                    <Sentence text={each} />
                  </li>
                ))}
              </ul>
            )}
            {(note.detail ?? []).map((line, index) => (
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
