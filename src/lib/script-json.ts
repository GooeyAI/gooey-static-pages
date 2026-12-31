/** JSON to write inside an inline <script>. `<` is escaped, so a value holding "</script>" (a model's answer, a
 *  transcript) can't end the script early; JavaScript reads `\u003c` back as `<`. */
export const scriptJson = (value: unknown, indent?: number): string =>
  JSON.stringify(value, null, indent).replace(/</g, "\\u003c");
