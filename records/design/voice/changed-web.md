# The texts changed in `web/`

Lane A of the chore of `REV-15.05-3` rewrote these texts of the workbench in the voice of
`.claude/skills/np-voice/SKILL.md`. A part in `${…}` is filled in as the text is shown. *(read out)* marks a text for a
screen reader alone.

## `web/plugins/about/index.ts`

- `` The browser did not let the page copy. Select the name and copy it. `` → `` The browser blocked copying. Select the name and copy it yourself. ``

## `web/plugins/analysis/index.ts`

- `` The saved file came back empty. `` → `` The exported file is empty. ``
- `` The browser did not let the page copy. Select the text and copy it. `` → `` The browser blocked copying. Select the text and copy it yourself. ``
- `` Bring a plot of Analysis to the front first. `` → `` No Analysis plot is active. Select one first. ``
- `` Copied the plot's Python: ${found.name}. `` → `` Copied the Python code of ${found.name}. ``
- `` The browser blocked the notebook's tab. ${file} is saved. Allow this page's pop-ups. `` → `` ${file} is saved, but the browser blocked its tab. Allow pop-ups for this page and open it again. ``

## `web/plugins/assistant/sent.ts`

- `` The request's pieces `` → `` Parts of the request ``

## `web/plugins/console/index.ts`

- `` Open a project to run Python beside it. `` → `` Open a project to use the console. ``
- `` The first source sent starts Python. `` → `` Python starts with the first code you run. ``
- `` A plain prompt: install the console extra for IPython. `` → `` Plain Python prompt. Install the console extra for IPython. ``
- `` Restart the console? Every name set in it is lost, and a source that runs is stopped. `` → `` Restarts the console. All its variables are lost, and running code is stopped. ``
- `` Enter runs the source, Shift+Enter starts a new line, Up or Down on the first or last line recalls the  `` → `` Enter runs the code, Shift+Enter starts a new line, Up or Down on the first or last line recalls earlier  ``
- `` sources sent, and Escape interrupts the source that runs `` → `` code, and Escape interrupts running code ``

## `web/plugins/library/chooser.ts`

- `` The model holds the same values. `` → `` No differences. ``
- `` Copy in and use `` → `` Copy and use ``
- `` in use here `` → `` in use ``

## `web/plugins/library/index.ts`

- `` The arrows move between the places. Enter or Space changes the model a study uses. `` → `` The arrows move between the cells. Enter or Space changes the model a study uses. ``

## `web/plugins/library/matrix.ts`

- `` This project holds no study yet. `` → `` This project has no studies yet. ``
- `` A dot marks the model a study uses. Press another place to change it. `` → `` A dot marks the model a study uses. Press another cell to change it. ``

## `web/plugins/study/map.ts`

- `` A change reaches ${part}. It reaches ${part}. `` *(read out)* → `` A change affects ${part}. It also affects ${part}. ``
- `` Point at a model to see what a change of it reaches. Press a cell to open it. `` → `` Point at a model to see what a change to it affects. Press a cell to open it. ``
- `` This project holds no study yet. `` → `` This project has no studies yet. ``
- `` The studies are being read. `` → `` Loading the studies… ``
- `` A fork, which follows another model `` → `` Fork of another model ``

## `web/plugins/views/chrome.ts`

- `` The browser did not let the page copy. Select the text and copy it. `` → `` The browser blocked copying. Select the text and copy it yourself. ``

## `web/plugins/views/equations/view.ts`

- `` Press to leave the term out. `` → `` Press to remove the term. ``
- `` Press to bring the term in. `` → `` Press to add the term. ``
- `` The model has every term that it can take. `` → `` The model already has all available terms. ``
- `` each equation's LaTeX, a blank line between two `` → `` the LaTeX of each equation, separated by blank lines ``
- `` nothing switches it here. `` → `` it cannot be changed here. ``
- `` The equations could not be set: ${reason} `` → `` Could not draw the equations. ${reason} ``

## `web/plugins/views/index.ts`

- `` Show the table's texts whole, or give its columns' widths back `` → `` Show full table texts or restore column widths ``

## `web/plugins/views/map/acts.ts`

- `` The browser did not let the page read the clipboard. Press Ctrl+V on the Vertices table. `` → `` The browser blocked access to the clipboard. Press Ctrl+V in the Vertices table instead. ``
- `` Linked: linked maps share the view last moved. `` → `` Linked. Linked maps share one view. ``
- `` The browser gave no canvas to draw the picture on. `` → `` The browser could not draw the picture. ``
- `` The browser drew no picture. `` → `` The browser could not draw the picture. ``
- `` The picture is saved. `` → `` Picture saved. ``
- `` The picture was not saved: ${reason} `` → `` Could not save the picture. ${reason} ``
- `` The ruler was refused: ${reason} `` → `` Could not measure the distance. ${reason} ``
- `` The marks are cleared. `` → `` Marks cleared. ``
- `` The ruler's ${on.ruler?.ends.length === 1 ? "second" : "first"} end at ${where}: Enter sets it. `` → `` The ruler's ${on.ruler?.ends.length === 1 ? "second" : "first"} end at ${where}. Enter sets it. ``
- `` Probe at ${where}: Enter places it. `` → `` Probe at ${where}. Enter places it. ``
- `` Cut at r = ${nm(on.pending.at[0])}: Enter places it. `` → `` Cut at r = ${nm(on.pending.at[0])}. Enter places it. ``
- `` This map takes no ${action.mark}. `` → `` This map does not support ${action.mark}s. ``
- `` ${action.mark === "probe" ? "Probe" : "Cut"} at the centre: arrows move it, Enter places it, Escape leaves. `` → `` ${action.mark === "probe" ? "Probe" : "Cut"} at the centre. Arrows move it, Enter places it, Escape cancels. ``
- `` The ruler's first end at the centre: arrows move it, Enter sets it, Escape leaves. `` → `` The ruler's first end is at the centre. Arrows move it, Enter sets it, Escape cancels. ``
- `` This map has no mark to move. `` → `` This map has no marks to move. ``
- `` No mark is chosen: [ and ] choose one, as a click on it does. `` → `` No mark is chosen. Press [ or ], or click a mark, to choose one. ``
- `` The ruler's second end at r = ${nm(end[0])}, z = ${nm(end[1])}: arrows move it, Enter sets it. `` → `` The ruler's second end is at r = ${nm(end[0])}, z = ${nm(end[1])}. Arrows move it, Enter sets it. ``
- `` No vertex is chosen: [ and ] choose one, as a click on it does. `` → `` No vertex is chosen. Press [ or ], or click a vertex, to choose one. ``

## `web/plugins/views/map/finding.ts`

- `` ${title}, picked: Enter unpicks it, Escape leaves. `` → `` ${title}, picked. Enter unpicks it, Escape exits. ``
- `` ${title}: Enter picks it, Escape leaves. `` → `` ${title}. Enter picks it, Escape exits. ``
- `` Cut ${mark.id}${cut ? `, ${cut.text}` : ""}: arrows or a click move it, Escape leaves. `` → `` Cut ${mark.id}${cut ? `, ${cut.text}` : ""}. Arrows or a click move it, Escape exits. ``
- `` ${said}: arrows or a click move it along ${handle?.axis ?? "its axis"}, Escape leaves. `` → `` ${said}. Arrows or a click move it along ${handle?.axis ?? "its axis"}, Escape exits. ``
- `` Vertex ${mark.index + 1}${point ? ` at r = ${nm(point[0])}, z = ${nm(point[1])}` : ""}: arrows or a click move it, Escape leaves. `` → `` Vertex ${mark.index + 1}${point ? ` at r = ${nm(point[0])}, z = ${nm(point[1])}` : ""}. Arrows or a click move it, Escape exits. ``

## `web/plugins/views/map/pointer.ts`

- `` The ruler from r = ${nm(r)}, z = ${nm(z)}: a click sets its other end. `` → `` Ruler from r = ${nm(r)}, z = ${nm(z)}. Click to set the other end. ``

## `web/plugins/views/map/properties.ts`

- `` A log scale draws a value at or below its low end in the low end's colour. `` → `` Values at or below the low end of a log scale have the colour of the low end. ``
- `` Values beyond the range take its end's colour. Colours from > Colours to reverses the colour map. `` → `` Values outside the range have the colour of the nearest end. Swap the two ends to reverse the colour map. ``
- `` Empty: a thousandth of the larger end's magnitude. `` → `` Blank: a thousandth of the larger end's magnitude. ``

## `web/plugins/views/map/reading.ts`

- `` The marks were refused: ${reason} `` → `` Could not load the marks. ${reason} ``

## `web/plugins/views/map/state.ts`

- `` This map takes no ${kind}. `` → `` This map does not support this action. ``

## `web/plugins/views/map/tools.ts`

- `` two clicks measure between them `` → `` two clicks measure the distance between them ``
- `` linked maps share the view last moved `` → `` linked maps share one view ``

## `web/plugins/views/map/words.ts`

- The key hints of a map stand as sentences, where semicolons joined them: `` P places a probe, C a cut; [ and ] choose … `` → `` P places a probe, C a cut. [ and ] choose … ``
- `` The map's own `` → `` Map default ``
- `` Shift with [ and ] or a click on a vertex selects a run, Shift and a drag a box of them `` → `` Shift with [ or ], or with a click, selects a range of vertices. Shift with a drag selects those in a box ``
- `` A click sets the ruler's first end, the next its second. `` → `` The first click sets one end of the ruler, the second sets the other. ``

## `web/plugins/views/molecule/view.ts`

- `` Mol* loaded but did not start: the view cannot draw the molecule. `` → `` Mol* did not start, so the molecule cannot be drawn. ``
- `` ${name}: a click picks it. `` → `` ${name}. Click to pick it. ``
- `` The molecule's file ${address} was refused: ${answer.status}. `` → `` Could not load the molecule's file (status ${answer.status}). ``
- `` The molecule's picture was not saved: ${reason} `` → `` Could not save the molecule's picture. ${reason} ``
- `` pinned molecules share the camera moved in any `` → `` linked molecules share one view ``
- `` ${file.name} taken. `` → `` ${file.name} uploaded. ``

## `web/plugins/views/plot/view.ts`

- `` The plot was not saved: ${reason} `` → `` Could not save the plot. ${reason} ``
- `` the table's columns, each value whole `` → `` the table's columns, with unrounded values ``
- `` The range the plot shows along this axis. A zoom, a pan and the wheel set it too. `` → `` The range shown along this axis. Zooming and panning change it too. ``
- `` Show the plotted values beside the plot, as the server writes them. `` → `` Shows the plotted values beside the plot. ``
- `` Show the series in the plot. A click on its entry in the key hides it too. `` → `` Shows the series in the plot. Clicking its entry in the key does the same. ``

## `web/plugins/views/revolved/view.ts`

- `` The field turned about the pore's axis `` → `` The field revolved about the pore axis ``
- `` Every part is hidden or clear. Show one in the group's settings. `` → `` All parts are hidden or fully transparent. Show one in the group's settings. ``
- `` The picture is saved. `` → `` Picture saved. ``
- `` The picture was not saved: ${reason} `` → `` Could not save the picture. ${reason} ``

## `web/plugins/views/stage.ts`

- `` The view is hidden: show it and save its picture again. `` → `` This view is hidden. Show it, then save the picture again. ``

## `web/plugins/views/table/sheet.ts`

- `` Drag, or press the left and right arrows, to set the column's width. Double-click, or press Enter, to show its  `` → `` Drag, or press the left and right arrows, to set the column's width. Double-click, or press Enter, to fit its  ``
- `` longest text whole, and again to give the width back. `` → `` longest text, and again to restore the width. ``
- `` Sort by ${column}: ascending, descending, then as read `` → `` Sort by ${column}: ascending, descending, then the original order ``

## `web/plugins/views/table/view.ts`

- `` Enter writes the number typed. Escape gives back the number read. `` → `` Enter saves the number. Escape restores the previous one. ``
- `` the rows shown, their mathematics as written `` → `` the rows shown, with formulas as LaTeX source ``
- `` The clipboard holds no text to paste. `` → `` The clipboard has no text to paste. ``
- `` The pasted rows are placed. `` → `` Rows pasted. ``

## `web/plugins/views/words.ts`

- `` An unknown error occurred. The browser's console has its details. `` → `` An unknown error occurred. The browser's console has the details. ``

## `web/src/frame/BottomPanel.tsx`

- `` ${n} lines hold the words typed. / 1 line holds the words typed. / No lines hold the words typed. `` *(read out)* → `` ${n} matches. / 1 match. / No matches. ``
- `` Waiting entries are dropped and running ones stopped. `` → `` Cancels waiting entries and stops running ones. ``
- `` Last news `` → `` Updated ``
- `` No line holds the words typed. `` → `` No matches. ``
- `` No problems: nothing is blocked. `` → `` No problems. Nothing is blocked. ``
- `` Not counted: blocked. See Problems. `` → `` Blocked, so not counted. See Problems. ``
- `` No value is changed from its default. `` → `` No changed values. ``
- `` Only these in the tree and the form `` → `` Show only these in the tree and form ``

## `web/src/frame/Dialogs.tsx`

- `` The project's folder: `` → `` Project folder: ``
- `` Choose a ${kind}: the project holds none. Create one first. `` → `` The project has no ${kind}. Create one first. ``
- `` A study pairs one model of each kind. `` → `` A study combines a molecular, a continuum and a physics model. ``
- `` The clone uses the same three models and holds a copy of ${study}'s own values and its sweep. It has no run. `` → `` The clone uses the same three models and has a copy of ${study}'s own values and sweep. It has no runs. ``
- `` The clone holds a copy of ${model}'s own values. `` → `` The clone has a copy of ${model}'s own values. ``
- `` The project then stands alone. `` → `` Project is self-contained. ``
- `` Copy them into the project `` → `` Copy to project ``
- `` A file moved later breaks its link. `` → `` Links break if files move. ``
- `` Link them where they lie `` → `` Link to originals ``
- `` A case file describes one complete run; its models and inputs come into the project. `` → `` A case file describes one complete run. Its models and input files are added to the project. ``
- `` Nothing is computed again. `` → `` Avoids computing results again. ``
- `` Include the store `` → `` Include the storage folder ``
- `` The workbench's server stops, and this page stops answering. `` → `` Stops the workbench's server. This page then stops working. ``
- `` These stop before they finish: ${entries}. `` → `` These running entries stop before they finish: ${entries}. ``
- `` To leave the server and its runs going, close this tab instead, and open its address again later. `` → `` To keep the server and its runs going, close this tab instead, and open the same address again later. ``

## `web/src/frame/FirstStudy.tsx`

- `` Making a study of ${ID}, fetched from the databank… `` → `` Fetching ${ID} and creating a study from it… ``
- `` Making a study of ${file.name}… `` → `` Creating a study from ${file.name}… ``
- `` Making a study of ${what}… `` → `` Creating a study from ${what}… ``
- `` One structure makes a study: a molecular model of the file, a continuum model of the defaults and the ePNP-NS model in NaCl. `` → `` Creates a study from one structure. The study has a molecular model of the file, a continuum model with default values and the ePNP-NS physics model in NaCl. ``
- `` ClyA, twelve chains of PDB entry 2WCD. It takes some minutes to prepare, and tens of minutes to solve. `` → `` ClyA, twelve chains of PDB entry 2WCD. Takes a few minutes to prepare and tens of minutes to solve. ``
- `` Make a model, or take a shipped one, in the Library `` → `` Create a model or use a shipped one in the Library ``

## `web/src/frame/FormAction.tsx`

- `` The browser did not let the page copy. Select the text and copy it. `` → `` The browser blocked copying. Select the text and copy it yourself. ``

## `web/src/frame/FormControl.tsx`

- `` None matches. `` → `` No matches. ``

## `web/src/frame/Help.tsx`

- `` A project holds the models you build and the studies … `` → `` A project contains the models you build and the studies … ``
- `` The suites on the left go from a structure to a result: Molecular, Meso, Continuum and Physics build the models. Study runs them, and Analysis shows the results. `` → `` The suites on the left take you from a structure to a result. Molecular, Meso, Continuum and Physics build the models, Study runs them, and Analysis shows the results. ``
- `` Pick an item in the project tree. Its values are in the properties. `` → `` Select an item in the project tree to see its values in the properties panel. ``
- `` A value changed from its default carries a diamond. The title bar counts them, and opens their list. `` → `` A diamond marks a value changed from its default. The title bar shows how many there are, and opens the list. ``
- `` A blocked build names the field to fix. `` → `` A blocked build shows which field to fix. ``

## `web/src/frame/Properties.tsx`

- `` ${studies} use this model. An edit changes it for each of them and leaves ${n} finished runs out of date, each point of a sweep counted. `` → `` ${studies} both use this model, so an edit here changes both. Their ${n} finished runs, including sweep points, would then no longer match the model. To change this study alone, fork the model first. ``
- the same for three studies or more → `` ${studies} all use this model, so an edit here changes all of them. … ``
- `` ${studies} use this model or a fork of it. … `` → `` ${studies} use this model or a fork of it, so an edit here changes both. … ``
- `` … leaves 1 finished run out of date … `` → `` … Their 1 finished run would then no longer match the model. … ``
- `` No value here is changed. `` → `` No changed values here. ``
- `` Reading `` → `` Loading ``
- `` Select an entry in ${suiteTitle}'s tree to see its values. `` → `` No entry is selected. Select an entry in the ${suiteTitle} tree to see its values. ``
- `` Select an item in the project tree to set its ${suiteTitle} values. `` → `` No item is selected. Select an item in the project tree to set its ${suiteTitle} values. ``

## `web/src/frame/Rail.tsx`

- `` Blocked: see Problems `` → `` Blocked. See Problems. ``
- `` A fork: it follows another model `` → `` Fork of another model ``
- `` Show or hide what ${each.name} holds `` → `` Show or hide the contents of ${each.name} ``
- `` No project is open. Start one in the view area. `` → `` No project is open. Create or open one on the start page. ``
- `` No study yet. A study uses one model of each kind. `` → `` No studies yet. Create one from a molecular, a continuum and a physics model. ``

## `web/src/frame/Requests.tsx`

- `` Reading the requests… `` → `` Loading requests… ``
- `` The requests cannot be read. `` → `` Could not load the requests. ``
- `` This stops the assistant's queued and running solves. `` → `` Stops the assistant's queued and running solves. ``

## `web/src/frame/Route.tsx`

- `` Open Project and properties first: this step's control stands there. `` → `` Open Project and properties first, because the control for this step is there. ``
- `` Press Next to go on. `` → `` Press Next to continue. ``

## `web/src/frame/Settings.tsx`

- `` The theme ${chosen} does not load, so the system's theme is used. `` → `` The theme ${chosen} could not be loaded. The system theme is used instead. ``
- `` Removes the results nothing uses and frees about ${usage.unused}. `` → `` Deletes unused results. Frees about ${usage.unused}. ``
- `` The store `` → `` Stored results ``
- `` Open a project to see its store. `` → `` Open a project to see its stored results. ``
- `` Press the keys with Ctrl or Alt, or Escape `` → `` Press the new keys with Ctrl or Alt. Escape cancels. ``
- `` No setting is set away from its default. `` → `` No modified settings. ``

## `web/src/frame/SuiteTree.tsx`

- `` Show or hide what ${node.label} holds `` → `` Show or hide the contents of ${node.label} ``

## `web/src/frame/ViewArea.tsx`

- `` A case file, its models and inputs, as a project. `` → `` A project with the models and inputs of a case file. ``
- `` A new project, then each step in turn, from your own structure or the example pore. `` → `` Creates a project and guides you through each step, from your own structure or the example pore. ``
- `` has no tool: its plugin did not load. `` → `` has no tools, because its plugin did not load. ``

## `web/src/frame/assistant/Column.tsx`

- `` The assistant cannot be read. ${why} `` → `` Could not load the assistant. ${why} ``

## `web/src/frame/assistant/Said.tsx`

- `` The value in the project has changed since. `` → `` Project value has since changed. ``
- `` Written by the model, not read from a run or a setting. `` → `` Written by the AI model, not read from a run or setting. ``
- `` (not from a run or a setting) `` → `` (not from a run or setting) ``
- `` All ${marked} numbers were written by the model, not read from a run or a setting. Check them before you use them. `` → `` All ${marked} numbers were written by the AI model, not read from a run or setting. Check them before use. ``
- `` 1 number was written by the model, not read from a run or a setting. Check it before you use it. `` → `` 1 number was written by the AI model, not read from a run or setting. Check it before use. ``
- `` ${marked} numbers were written by the model, not read from a run or a setting. Check them before you use them. `` → `` ${marked} numbers were written by the AI model, not read from a run or setting. Check them before use. ``

## `web/src/frame/assistant/Service.tsx`

- `` Your current key is for the previous address. Paste a key if the new service needs one. `` → `` Your current key is for the previous address. If the new service needs a key, paste one. ``
- `` Edits apply immediately, and you can undo them. Deletions and solves need your approval. `` → `` Edits apply immediately and can be undone. Deletions and solves need approval. ``
- `` The assistant cannot be read. `` → `` Could not load the assistant. ``
- `` Your key was for the previous address. Paste a key if the new service needs one. `` → `` Your key was for the previous address. If the new service needs a key, paste one. ``

## `web/src/frame/commands.ts`

- `` The active view is alone in its area. `` → `` Cannot split this area, because it has only one view. ``
- `` The active view is alone in its area. `` → `` This area has no other views to close. ``
- `` This suite's default views and pane sizes come back. Its other views close. `` → `` Restores the default views and pane sizes of this suite. Closes its other views. ``

## `web/src/frame/layouts.ts`

- `` Every view of this suite closes, and this layout's views open. `` → `` Replaces all open views in this suite. ``

## `web/src/frame/store.ts`

- `` The workbench's server restarted, so the page read everything again. `` → `` Server restarted. Page updated. ``
- `` The workbench's server restarted, so the page read everything again. The queue went with it, so this did not finish: ${names}. Queue it again to run it. `` → `` The server restarted, and its queue was lost. This entry did not finish: ${names}. Queue it again to run it. ``
- `` The workbench's server restarted, so the page read everything again. The queue went with it, so these did not finish: ${names}. Queue them again to run them. `` → `` The server restarted, and its queue was lost. These entries did not finish: ${names}. Queue them again to run them. ``
- `` The connection to the workbench's server is lost. The page reconnects by itself, then reads again what changed. `` → `` Connection lost. Reconnecting… ``

## `web/src/platform/loader.ts`

- `` it is written for interface ${listed.api}, and this workbench serves ${ours} `` → `` it needs plugin interface ${listed.api}, but this workbench has ${ours} ``
- `` its module is written for interface ${given(plugin.api)}, and this workbench serves ${ours} `` → `` its module needs plugin interface ${given(plugin.api)}, but this workbench has ${ours} ``

## `web/src/platform/words.ts`

- `` An unknown error occurred. The browser's console has its details. `` → `` An unknown error occurred. The browser's console has the details. ``
