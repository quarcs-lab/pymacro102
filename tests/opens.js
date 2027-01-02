// Opens a whole page without a browser, as it stands in a notebook: runs its script with its own packed text, and writes what it draws.
const vm = require("vm"), html = require("fs").readFileSync(0, "utf8");
const [, packed] = html.match(/id="page">([^]*?)<\/script>/), [, script] = html.match(/<script>([^]*?)<\/script>/);
class Part {
  constructor() { Object.assign(this, { children: [], dataset: {}, style: {}, className: "", textContent: "" }); this.classList = { add() {}, remove() {}, toggle() {}, contains: () => false }; }
  appendChild(e) { this.children.push(e); return e; } append() {} prepend() {} after() {} replaceChildren() {} setAttribute() {} removeAttribute() {} addEventListener() {} focus() {}
  querySelector() { return new Part(); } querySelectorAll() { return []; }
}
const parts = { page: Object.assign(new Part(), { textContent: packed }) };
let drawn = null;
const document = { body: { clientWidth: 800, scrollHeight: 600 }, head: new Part(), createElement: () => new Part(), getElementById: (id) => (parts[id] ||= new Part()) };
const window = { addEventListener() {}, Plotly: { react: (chart, data, layout) => { drawn = { data, layout }; }, purge() {} } };
vm.runInNewContext(script, { document, window, atob, TextDecoder, requestAnimationFrame: (act) => act(), setInterval: () => 1, clearInterval() {}, setTimeout: () => 1, clearTimeout() {}, console });
process.stdout.write(JSON.stringify({ title: parts.title.textContent, story: parts.story.textContent, lines: drawn.data.length }));
