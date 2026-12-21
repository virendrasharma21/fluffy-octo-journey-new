// Vim-style keyboard navigation for the DKG view.
import type { LayoutMode } from "./render";

export type KeyboardCallbacks = {
  nextNode: () => void;
  prevNode: () => void;
  panLeft: () => void;
  panRight: () => void;
  panUp?: () => void;
  panDown?: () => void;
  zoomIn: () => void;
  zoomOut: () => void;
  fit: () => void;
  openDetail: () => void;
  openAudit: () => void;
  closeAll: () => void;
  setLayout: (mode: LayoutMode) => void;
  toggleDifficulty: (tier: number) => void;
  toggleNodeType: (kind: "var" | "eq" | "mod") => void;
  focusFilter: () => void;
  help: () => void;
  firstNode: () => void;
  lastNode: () => void;
  showPath?: () => void;
  addToStack?: () => void;
  exportStack?: () => void;
};

export function installKeyboard(root: HTMLElement, cb: KeyboardCallbacks): () => void {
  let pendingL = false;
  let lastG = 0;
  const handler = (ev: KeyboardEvent) => {
    if (root.classList.contains("hidden")) return;
    const target = ev.target as HTMLElement | null;
    if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable)) {
      return;
    }

    // Layout chord: "L" then F/S/T.
    if (pendingL) {
      pendingL = false;
      if (ev.key === "F" || ev.key === "f") {
        cb.setLayout("force");
        ev.preventDefault();
        return;
      }
      if (ev.key === "S" || ev.key === "s") {
        cb.setLayout("sugiyama");
        ev.preventDefault();
        return;
      }
      if (ev.key === "T" || ev.key === "t") {
        cb.setLayout("tree");
        ev.preventDefault();
        return;
      }
    }

    switch (ev.key) {
      case "?":
        cb.help();
        ev.preventDefault();
        break;
      case "Escape":
        cb.closeAll();
        break;
      case "j":
      case "ArrowDown":
        cb.nextNode();
        ev.preventDefault();
        break;
      case "k":
      case "ArrowUp":
        cb.prevNode();
        ev.preventDefault();
        break;
      case "h":
      case "ArrowLeft":
        cb.panLeft();
        ev.preventDefault();
        break;
      case "l":
      case "ArrowRight":
        cb.panRight();
        ev.preventDefault();
        break;
      case "+":
      case "=":
        cb.zoomIn();
        ev.preventDefault();
        break;
      case "-":
        cb.zoomOut();
        ev.preventDefault();
        break;
      case "0":
        cb.fit();
        ev.preventDefault();
        break;
      case "Enter":
      case "o":
        cb.openDetail();
        ev.preventDefault();
        break;
      case "a":
        cb.openAudit();
        ev.preventDefault();
        break;
      case "L":
        pendingL = true;
        ev.preventDefault();
        break;
      case "F":
        cb.focusFilter();
        ev.preventDefault();
        break;
      case "P":
        cb.showPath?.();
        ev.preventDefault();
        break;
      case "s":
        cb.addToStack?.();
        ev.preventDefault();
        break;
      case "X":
        cb.exportStack?.();
        ev.preventDefault();
        break;
      case "V":
        cb.toggleNodeType("var");
        ev.preventDefault();
        break;
      case "E":
        cb.toggleNodeType("eq");
        ev.preventDefault();
        break;
      case "M":
        cb.toggleNodeType("mod");
        ev.preventDefault();
        break;
      case "1":
      case "2":
      case "3":
      case "4":
      case "5":
        cb.toggleDifficulty(Number(ev.key));
        ev.preventDefault();
        break;
      case "g": {
        const now = Date.now();
        if (now - lastG < 400) {
          cb.firstNode();
          lastG = 0;
          ev.preventDefault();
        } else {
          lastG = now;
        }
        break;
      }
      case "G":
        cb.lastNode();
        ev.preventDefault();
        break;
    }
  };
  window.addEventListener("keydown", handler);
  return () => window.removeEventListener("keydown", handler);
}
