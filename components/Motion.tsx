"use client";

import { useEffect } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";

gsap.registerPlugin(ScrollTrigger);

/*
  Scroll motion, driven by data attributes so sheets stay server components. Everything is
  server-rendered in its final state; tweens run `from` it, so the page reads fine without JS
  and under reduced motion (where none of this runs).

  data-fill  block uncovers one 24px row at a time, like Fill Down
  data-bar   in-cell data bar grows from the left
*/

const ROW = 24;

export function Motion() {
  useEffect(() => {
    const mm = gsap.matchMedia();

    mm.add("(prefers-reduced-motion: no-preference)", () => {
      const top = parseInt(getComputedStyle(document.documentElement).getPropertyValue("--top")) || 64;
      const lenis = new Lenis({ anchors: { offset: -top } });
      lenis.on("scroll", ScrollTrigger.update);
      const tick = (time: number) => lenis.raf(time * 1000);
      gsap.ticker.add(tick);
      gsap.ticker.lagSmoothing(0);

      gsap.utils.toArray<HTMLElement>("[data-fill]").forEach((el) => {
        if (el.getBoundingClientRect().top < window.innerHeight * 0.85) return;
        const rows = Math.max(1, Math.round(el.offsetHeight / ROW));
        gsap.fromTo(
          el,
          { clipPath: "inset(0 0 100% 0)" },
          {
            clipPath: "inset(0 0 0% 0)",
            duration: Math.min(0.9, 0.05 * rows + 0.1),
            ease: `steps(${rows})`,
            clearProps: "clipPath",
            scrollTrigger: { trigger: el, start: "top 85%", once: true },
          },
        );
      });

      gsap.utils.toArray<HTMLElement>("[data-bar]").forEach((el) => {
        gsap.from(el, {
          scaleX: 0,
          transformOrigin: "left center",
          duration: 0.9,
          ease: "power3.out",
          scrollTrigger: { trigger: el, start: "top 90%", once: true },
        });
      });

      return () => {
        gsap.ticker.remove(tick);
        lenis.destroy();
      };
    });

    return () => mm.revert();
  }, []);

  return null;
}
