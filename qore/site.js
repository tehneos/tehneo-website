// Zaglavlje: pozadina nakon pomicanja i mobilni izbornik
{
  const header = document.querySelector("header");
  const button = document.querySelector('button[aria-controls="mobile-nav"]');
  const nav = document.getElementById("mobile-nav");
  const solid = ["glass-strong", "border-x-0", "border-t-0"];
  const clear = ["border-b", "border-transparent", "bg-transparent"];
  const paint = () => {
    const open = !nav.hidden;
    const on = scrollY > 12 && !open;
    solid.forEach((c) => header.classList.toggle(c, on));
    clear.forEach((c) => header.classList.toggle(c, !on));
    header.classList.toggle("bg-graphite", open);
  };
  const setOpen = (open) => {
    nav.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
    document.body.style.overflow = open ? "hidden" : "";
    const [a, b] = button.querySelectorAll("span > span");
    a.style.cssText = open ? "top:6px;rotate:45deg" : "";
    b.style.cssText = open ? "top:6px;rotate:-45deg" : "";
    paint();
  };
  button.addEventListener("click", () => setOpen(nav.hidden));
  nav.addEventListener("click", (e) => e.target.closest("a") && setOpen(false));
  addEventListener("keydown", (e) => e.key === "Escape" && !nav.hidden && setOpen(false));
  addEventListener("scroll", paint, { passive: true });
  paint();
}

// Obrasci. Slanje još nije spojeno: nakon odabira e-mail usluge ovdje treba poslati podatke.
{
  const form = document.querySelector("form");
  if (form) {
    const choose = () => {
      const radio = document.getElementById("deviceType-" + location.hash.slice(1));
      if (radio) radio.checked = true;
    };
    choose();
    addEventListener("hashchange", choose);

    const photo = document.getElementById("photo");
    photo?.addEventListener("change", () => {
      const file = photo.files[0];
      const label = document.querySelector('label[for="photo"] span');
      if (!file) return;
      if (file.size > 4 * 1024 * 1024) {
        photo.value = "";
        label.textContent = "Slika je veća od 4 MB. Odaberite manju.";
      } else label.textContent = file.name;
    });

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const note = document.getElementById("poruka-obrasca");
      note.hidden = false;
      note.textContent = "Ovo je pregled stranice: obrazac je ispravno popunjen, ali ništa nije poslano.";
    });
  }
}

// Padajući izbornik Usluge
document.querySelectorAll('.q-pad').forEach(function (d) {
  document.addEventListener('click', function (e) { if (!d.contains(e.target)) d.open = false; });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') { d.open = false; d.querySelector('summary').focus(); } });
  d.addEventListener('click', function (e) { if (e.target.closest('a')) d.open = false; });
});
