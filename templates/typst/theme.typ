// KPF-OS Canonical Self-Contained Typst Theme
// Zero external preview dependencies required; compiles offline cleanly.

#let ink = rgb("#1B2430")
#let slate = rgb("#526072")
#let accent = rgb("#B45309")
#let tint = rgb("#F8F9FA")
#let rule-color = rgb("#D6DCE5")

#let callout(msg) = block(
  width: 100%,
  inset: (left: 12pt, right: 10pt, top: 8pt, bottom: 8pt),
  fill: tint,
  stroke: (left: 2.5pt + accent),
  radius: (right: 2pt),
  {
    set text(size: 10pt, style: "italic", fill: ink)
    msg
  },
)

#let kpf-rule() = {
  v(0.4em)
  line(length: 100%, stroke: 0.5pt + rule-color)
  v(0.4em)
}

#let blank-line() = box(width: 1fr, line(length: 100%, stroke: 0.5pt + rule-color))

#let kpf-table(cols, ..cells) = {
  v(0.4em)
  table(
    columns: cols,
    inset: 7pt,
    stroke: 0.5pt + rule-color,
    fill: (_, row) => if row == 0 { tint } else { none },
    ..cells,
  )
  v(0.5em)
}

#let kpf-doc(
  title: "",
  subtitle: "",
  version: "1.0.0",
  body,
) = {
  set document(title: title)
  set page(
    paper: "us-letter",
    margin: (top: 0.9in, bottom: 0.9in, left: 0.95in, right: 0.95in),
    header: context {
      if counter(page).get().first() > 1 [
        #set text(size: 8.5pt, fill: slate)
        #title
        #h(1fr)
        v#version
      ]
    },
    footer: context {
      if counter(page).get().first() > 1 [
        #set text(size: 8.5pt, fill: slate)
        #h(1fr)
        #counter(page).display()
      ]
    },
  )

  set text(size: 10.5pt, fill: ink)
  set par(leading: 0.72em, spacing: 0.95em, justify: false)
  show heading: set block(sticky: true)

  show heading.where(level: 1): it => {
    v(1.2em, weak: true)
    text(size: 18pt, weight: "bold", fill: ink, it.body)
    v(0.2em)
    line(length: 100%, stroke: 0.6pt + rule-color)
    v(0.6em)
  }

  show heading.where(level: 2): it => {
    v(0.95em, weak: true)
    text(size: 13pt, weight: "bold", fill: ink, it.body)
    v(0.35em)
  }

  show heading.where(level: 3): it => {
    v(0.7em, weak: true)
    text(size: 11pt, weight: "semibold", fill: accent, it.body)
    v(0.25em)
  }

  // Title Page
  v(1.5in)
  text(size: 28pt, weight: "bold", fill: ink, title)
  v(0.6em)
  if subtitle != "" {
    text(size: 12.5pt, fill: slate, subtitle)
    v(1.2em)
  }
  line(length: 35%, stroke: 2pt + accent)
  v(0.8em)
  text(size: 9.5pt, fill: slate, "Edition v" + version)
  pagebreak()

  body
}
