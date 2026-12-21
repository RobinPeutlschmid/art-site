// Videos: swap the still for the player on click.
document.addEventListener("click", (e) => {
  const v = e.target.closest("a.video");
  if (!v || e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault();
  const f = document.createElement("iframe");
  const extra = v.dataset.params ? "&" + v.dataset.params : "";
  f.src = `https://www.youtube-nocookie.com/embed/${v.dataset.id}?autoplay=1&rel=0${extra}`;
  f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
  f.allowFullscreen = true;
  f.referrerPolicy = "strict-origin-when-cross-origin";
  f.title = "Video player";
  f.className = "video-player";
  v.replaceWith(f);
  f.focus();
});

// Wipe: the range input drives a clip on the upper image.
document.querySelectorAll("[data-wipe]").forEach((w) => {
  const range = w.querySelector("input");
  const set = () => w.style.setProperty("--x", range.value + "%");
  range.addEventListener("input", set);
  set();
  w.querySelectorAll("[data-show]").forEach((b) =>
    b.addEventListener("click", () => {
      w.querySelectorAll("[data-show]").forEach((o) => o.setAttribute("aria-pressed", o === b));
      w.querySelectorAll("[data-layer]").forEach((i) => (i.hidden = i.dataset.layer !== b.dataset.show));
    })
  );
});

// Stills: open large, arrow keys move between them.
const stills = [...document.querySelectorAll("a[data-zoom]")];
if (stills.length) {
  const d = document.createElement("dialog");
  d.className = "zoom";
  d.setAttribute("aria-label", "Large still");
  const img = new Image();
  const close = document.createElement("button");
  close.type = "button";
  close.textContent = "Close";
  d.append(img, close);
  document.body.append(d);
  let at = 0;
  const show = (i) => {
    at = (i + stills.length) % stills.length;
    img.src = stills[at].href;
    img.alt = stills[at].querySelector("img").alt;
  };
  stills.forEach((a, i) =>
    a.addEventListener("click", (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      show(i);
      d.showModal();
    })
  );
  d.addEventListener("click", () => d.close());
  d.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") show(at + 1);
    if (e.key === "ArrowLeft") show(at - 1);
  });
}
