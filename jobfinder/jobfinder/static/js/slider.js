document.addEventListener("DOMContentLoaded", () => {
  const slider = document.querySelector("[data-slider]");
  if (!slider) return;

  const slides = slider.querySelector("[data-slides]");
  const prev = slider.querySelector("[data-prev]");
  const next = slider.querySelector("[data-next]");

  const step = () => {
    // scroll by one card width + gap (approx)
    const card = slides.querySelector(".t-card");
    if (!card) return 320;
    const styles = window.getComputedStyle(slides);
    const gap = parseInt(styles.columnGap || styles.gap || "16", 10);
    return card.getBoundingClientRect().width + gap;
  };

  prev.addEventListener("click", () => slides.scrollBy({ left: -step(), behavior: "smooth" }));
  next.addEventListener("click", () => slides.scrollBy({ left: step(), behavior: "smooth" }));

  // Optional: auto-advance every 4s
  setInterval(() => {
    if (document.hidden) return;
    slides.scrollBy({ left: step(), behavior: "smooth" });
  }, 4000);
});
