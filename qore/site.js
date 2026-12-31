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
    button.querySelector("b").textContent = open ? "Zatvori" : "Izbornik";
    document.body.style.overflow = open ? "hidden" : "";
    const [a, b] = button.querySelectorAll("span > span");
    a.style.cssText = open ? "top:6px;rotate:45deg" : "";
    b.style.cssText = open ? "top:6px;rotate:-45deg" : "";
    paint();
  };
  button.addEventListener("click", () => setOpen(nav.hidden));
  nav.addEventListener("click", (e) => e.target.closest("a") && setOpen(false));
  addEventListener("keydown", (e) => {
    if (e.key !== "Escape" || nav.hidden) return;
    setOpen(false);
    button.focus();
  });
  matchMedia("(min-width: 48rem)").addEventListener("change", () => nav.hidden || setOpen(false));
  addEventListener("scroll", paint, { passive: true });
  paint();
}

// Obrasci. Podatke prima api/upit.mjs.
{
  const form = document.querySelector("form");
  if (form) {
    const choose = () => {
      const id = location.hash.slice(1);
      const radio = document.getElementById("deviceType-" + id) || document.getElementById("tema-" + id);
      if (!radio) return;
      radio.checked = true;
      if (radio.name === "tema" && matchMedia("(max-width: 63.99rem)").matches) document.getElementById("poruka").scrollIntoView();
    };
    choose();
    addEventListener("hashchange", () => {
      choose();
      if (!document.getElementById(location.hash.slice(1))) scrollTo({ top: 0 });
    });

    const photo = document.getElementById("photo");
    // Fotografije s mobitela smanjimo prije slanja.
    const smanji = async (file) => {
      const slika = await createImageBitmap(file, { imageOrientation: "from-image" });
      const omjer = Math.min(1, 2000 / Math.max(slika.width, slika.height));
      const platno = document.createElement("canvas");
      platno.width = Math.round(slika.width * omjer);
      platno.height = Math.round(slika.height * omjer);
      platno.getContext("2d").drawImage(slika, 0, 0, platno.width, platno.height);
      const blob = await new Promise((r) => platno.toBlob(r, "image/jpeg", 0.85));
      const prijenos = new DataTransfer();
      prijenos.items.add(new File([blob], file.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" }));
      photo.files = prijenos.files;
    };
    photo?.addEventListener("change", async () => {
      const file = photo.files[0];
      const label = document.querySelector('label[for="photo"] span');
      if (!file) { label.textContent = "Odaberite sliku"; return; }
      const button = form.querySelector('button[type="submit"]');
      button.disabled = true;
      label.textContent = "Pripremamo sliku…";
      try {
        if (file.size > 1024 * 1024) await smanji(file);
      } catch { /* ostaje izvorna slika */ }
      button.disabled = false;
      if (photo.files[0].size > 4 * 1024 * 1024) {
        photo.value = "";
        label.textContent = "Slika je veća od 4 MB. Odaberite manju.";
      } else label.textContent = file.name;
    });

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const note = document.getElementById("poruka-obrasca");
      const button = form.querySelector('button[type="submit"]');
      if (button.disabled) return;
      const show = (text) => { note.hidden = false; note.textContent = text; };
      button.disabled = true;
      show("Šaljemo…");
      try {
        const r = await fetch("/api/upit", { method: "POST", body: new FormData(form) });
        const data = await r.json().catch(() => ({}));
        if (r.ok && data.ok) {
          form.reset();
          const label = document.querySelector('label[for="photo"] span');
          if (label) label.textContent = "Odaberite sliku";
          show("Hvala, poruka je poslana. Javit ćemo vam se e-mailom ili telefonom.");
        } else if (r.status === 400 || r.status === 413) show(data.poruka || "Provjerite podatke i sliku.");
        else throw new Error();
      } catch {
        show("Poruka nije poslana. Nazovite nas na +385 91 175 5515 ili pišite na servis@qore.hr.");
      } finally {
        button.disabled = false;
      }
    });
  }
}

// Padajući izbornik Usluge
document.querySelectorAll('.q-pad').forEach(function (d) {
  document.addEventListener('click', function (e) { if (!d.contains(e.target)) d.open = false; });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') { d.open = false; d.querySelector('summary').focus(); } });
  d.addEventListener('click', function (e) { if (e.target.closest('a')) d.open = false; });
});

// Naslovnica na mobitelu: prva dva proizvoda, ostali na gumb
{
  const list = document.getElementById("d-l");
  const more = document.querySelector(".d-sve");
  if (list && more) {
    list.classList.add("d-dva");
    more.hidden = false;
    more.addEventListener("click", () => {
      list.classList.remove("d-dva");
      more.hidden = true;
      const next = list.children[2];
      next.tabIndex = -1;
      next.style.outline = "none";
      next.focus({ preventScroll: true });
    });
  }
}
