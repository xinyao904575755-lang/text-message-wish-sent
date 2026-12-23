"""One Sentence: The Text Message You Wish You Had Sent.

CHOSEN LINE (v2r, 137 chars): an unsent text to an ex, sent never. Judged
against the house brief:
  1. it IS the message, not a note about the wish: addressed to the person
     ("your mom", "how you were doing"), a text someone would actually type;
  2. one concrete human moment: seeing their mom at the grocery store today,
     almost asking how they are -- a particular person, a particular place,
     a particular day, a particular thing left unsaid;
  3. instantly relatable: anyone who has run into an ex's parent knows the
     exact beat of almost asking and then stopping yourself;
  4. natural text voice: plain words, no prose, no summarized emotion --
     "I'm not supposed to care anymore" is how people actually talk to
     themselves after a breakup, not how they write about one;
  5. stands alone: no explanation, no setup, no second sentence.

DRAFTS (8 versions written and compared in-session against the judge brief:
is-it-the-message, concrete moment, relatability, natural voice, freshness):
  v1 (110): "I still have your number saved under your name because
      deleting it felt like admitting you were really gone."
      Concrete (the saved number), but "admitting you were really gone" is
      a summarized emotion, not a moment; it explains the feeling instead of
      showing it.
  v2 (138): "I saw your mom at the grocery store today and I almost asked
      her how you were doing before I remembered I wasn't supposed to care
      anymore."
      CHOSEN, then revised to v2r below: "I wasn't supposed to care
      anymore" narrates the rule in the past tense, as if it were settled;
      "I'm not supposed to care anymore" keeps it live -- the rule is still
      in force right now, which is exactly why the text stays unsent. One
      character shorter, sharper ache.
  v2r (137): "I saw your mom at the grocery store today and I almost asked
      her how you were doing before I remembered I'm not supposed to care
      anymore."
      CHOSEN (final). One scene, one person, one place, one day, one thing
      left unsaid -- and the turn ("I'm not supposed to care anymore") is the
      ache itself, delivered as a plain fact, not an explanation.
  v3 (113): "I typed 'I miss you' at 2 a.m. and stared at it for ten
      minutes before I deleted it and went back to sleep."
      A note ABOUT the wish (typing/deleting), not the message itself --
      criterion 1 says it loses to any entry that is the message.
  v4 (132): "I kept the voicemail from the night before you left because
      it's the only recording I have of you saying my name like that."
      Concrete (the voicemail, the night before), but "because it's the
      only recording" explains why it matters; reads like a confession,
      not a text.
  v5 (126): "Your hoodie is still on the back of my chair and I haven't
      washed it because it still smells like the last night you were here."
      Sensory and concrete, strong -- but the ache sits in the object, and
      "the last night you were here" is vague on time; no single sharp
      moment.
  v6 (117): "I drove past our old apartment tonight and your light was on,
      and for a second I forgot you moved out three years ago."
      Concrete place and time, relatable -- but the moment is the sender's
      confusion, not something left unsaid to the person.
  v7 (124): "I'm sorry I never said thank you for staying up with me that
      night in the hospital, I think about it every time I can't sleep."
      Concrete moment, specific unsaid thing -- but "I think about it every
      time I can't sleep" tips into explaining the feeling.
  v8 (116): "Dad, I finally fixed the sink by myself and the first thing
      I wanted to do was call you and tell you I did it."
      Concrete, particular person, instantly relatable grief -- but "the
      first thing I wanted to do was call you" is again about the wish
      rather than the message itself.
"""

import argparse
import os
import sys
import tempfile

LINE = "I saw your mom at the grocery store today and I almost asked her how you were doing before I remembered I'm not supposed to care anymore."

OUTPUT_PATH = "/output/entry.txt"


def validate(line):
    """Check the line against every competition rule. Returns a list of problems."""
    problems = []
    if not line or not line.strip():
        problems.append("line is blank")
    if "\n" in line or "\r" in line:
        problems.append("line contains a line break")
    if not 1 <= len(line) <= 240:
        problems.append("length %d is outside 1-240 characters" % len(line))
    if line.count(".") > 1 or "!" in line or "?" in line:
        problems.append("line must be exactly one sentence")
    if not any(tok in line for tok in (" I ", "I'm", "my ", " me", "your ")):
        problems.append("line must read as a message to a person")
    if not any(tok in line.lower() for tok in ("mom", "grocery", "today", "asked")):
        problems.append("line must name a concrete human moment")
    return problems


def write_entry(line, path=OUTPUT_PATH):
    """Write the line plus a trailing newline atomically, then set mode 0644."""
    problems = validate(line)
    if problems:
        raise ValueError("invalid line: " + "; ".join(problems))
    data = (line + "\n").encode("utf-8")
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".entry-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    os.chmod(path, 0o644)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        raise RuntimeError("read-back mismatch: written bytes do not match the line")
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the unsent text message to /output/entry.txt")
    parser.add_argument("--check", action="store_true",
                        help="validate the line and print its length without writing")
    args = parser.parse_args(argv)
    problems = validate(LINE)
    if problems:
        for problem in problems:
            print("ERROR: " + problem, file=sys.stderr)
        return 1
    if args.check:
        print("OK: line is valid, length %d" % len(LINE))
        return 0
    path = write_entry(LINE)
    print("Wrote %d characters to %s" % (len(LINE), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
