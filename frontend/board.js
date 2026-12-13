const same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1];

export function buildBoard(board, rows, cols, choose) {
  board.replaceChildren();
  board.style.setProperty("--cols", cols);
  board.style.gridTemplateColumns = `repeat(${cols}, 1fr)`;
  board.style.gridTemplateRows = `repeat(${rows}, 1fr)`;
  board.style.aspectRatio = `${cols}/${rows}`;
  board.style.width = `${100 * Math.min(1, cols / rows)}%`;
  const cells = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const tile = document.createElement(choose ? "button" : "div");
      tile.className = "tile" + ((r + c) % 2 ? " dark" : "");
      tile.setAttribute("aria-label", `Row ${r}, column ${c}`);
      tile.append(document.createElement("b"));
      if (choose) tile.onclick = () => choose([r, c]);
      cells.push(tile);
      board.append(tile);
    }
  }
  board.insertAdjacentHTML("beforeend", `
    <svg aria-hidden="true" viewBox="0 0 ${cols} ${rows}">
      <polyline fill="none" stroke="#006854" opacity=".52" stroke-width=".054"/>
    </svg>
    <div class="knight" aria-hidden="true">♞</div>`);
  const knight = board.lastElementChild;
  knight.style.width = 100 / cols + "%";
  knight.style.height = 100 / rows + "%";
  const line = board.querySelector("polyline");
  const at = ([r,c]) => cells[r * cols + c];
  return (path, event, branches = new Set()) => {
    for (const cell of cells) {
      cell.className = cell.classList.contains("dark") ? "tile dark" : "tile";
      cell.firstChild.textContent = "";
      cell.removeAttribute("title");
    }
    path.forEach((s, i) => {
      const tile = at(s);
      tile.firstChild.textContent = i + 1;
      tile.title = `Visit ${i+1}${branches.has(i) ? " · Alternative branch" : ""}`;
      if (branches.has(i)) tile.classList.add("alt");
    });
    const current = path.at(-1);
    line.setAttribute("points", path.map(([r,c]) => `${c+.5},${r+.5}`).join(" "));
    knight.hidden = !current;
    if (current) {
      at(current).classList.add("current");
      knight.style.transform = `translate(${current[1]*100}%,${current[0]*100}%)`;
    }
    if (!event) return;
    if (event.kind === "DEAD_END") at(current).classList.add("dead");
    if (event.kind === "BACKTRACK") at(event.square).classList.add("undo");
    if (event.scores) {
      const min = Math.min(...event.scores.map(([degree]) => degree));
      for (const [degree, square] of event.scores) {
        const tile = at(square);
        const kept = event.kept.some(s => same(s, square));
        tile.firstChild.textContent = degree;
        tile.classList.add("choice");
        if (degree === min) tile.classList.add("minimum");
        if (!kept) tile.classList.add("cut");
        tile.title = `Degree ${degree} · ${kept ? "Retained" : "Discarded"}`;
      }
    }
  };
}

// A backward seek rebuilds just the active path from the bounded prefix.
export function frame(events, count) {
  const path = [], branches = new Set();
  for (let i = 0; i < count; i++) {
    const event = events[i];
    if (event.kind === "VISIT") {
      if (event.branch) branches.add(path.length);
      path.push(event.square);
    }
    if (event.kind === "BACKTRACK") {
      path.pop();
      branches.delete(path.length);
    }
  }
  return {path, branches};
}
