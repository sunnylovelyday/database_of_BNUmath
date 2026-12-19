const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const fixture = [
  {path: '考试题目/[1]大一上/[1-1]数学分析1/2025级/期中 #1.pdf', name: '期中 #1.pdf', category: '考试题目', course: '数学分析1', size: 10},
  {path: '考试题目/[1]大一上/[1-1]数学分析1/资料 & 答案.zip', name: '资料 & 答案.zip', category: '考试题目', course: '数学分析1', size: 20},
  {path: '考试题目/[2]大一下/[2-1]数学分析2/期末.pdf', name: '期末.pdf', category: '考试题目', course: '数学分析2', size: 30},
  {path: '教材答案/参考答案.zip', name: '参考答案.zip', category: '教材答案', course: '', size: 40},
];

class Element {
  constructor(tagName) {
    this.tagName = tagName.toUpperCase();
    this.children = [];
    this.dataset = {};
    this.classList = {toggle() {}};
    this.value = '';
    this.textContent = '';
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  setAttribute(name, value) { this[name] = value; }
}

function descendants(element) {
  return element.children.flatMap(child => [child, ...descendants(child)]);
}

async function loadPage(hostname, entries = fixture) {
  const elements = Object.fromEntries(
    ['search', 'course', 'status', 'files'].map(id => [id, new Element('div')]),
  );
  const buttons = ['', '考试题目', '教材答案', '其他资料'].map(category => {
    const button = new Element('button');
    button.dataset.category = category;
    return button;
  });
  const document = {
    getElementById(id) { return elements[id]; },
    querySelectorAll() { return buttons; },
    createElement(tag) { return new Element(tag); },
  };
  vm.runInNewContext(script, {
    document,
    location: {hostname},
    fetch: async () => ({ok: true, json: async () => entries}),
  });
  await new Promise(resolve => setImmediate(resolve));
  return {elements, buttons};
}

function articles(elements) {
  return descendants(elements.files).filter(el => el.tagName === 'ARTICLE');
}

function firstLink(article) {
  return descendants(article).find(el => el.tagName === 'A');
}

(async () => {
  const {elements, buttons} = await loadPage('127.0.0.1');
  assert.equal(articles(elements).length, fixture.length);
  assert.deepEqual(elements.course.children.map(option => option.value).sort(), ['数学分析1', '数学分析2']);

  elements.course.value = '数学分析1';
  elements.course.onchange();
  assert.equal(articles(elements).length, 2);

  elements.course.value = '';
  elements.search.value = '#1';
  elements.search.oninput();
  assert.equal(articles(elements).length, 1);
  assert.match(firstLink(articles(elements)[0]).href, /%231\.pdf$/);
  assert.ok(descendants(elements.files).filter(el => el.tagName === 'DETAILS').every(el => el.open));

  elements.search.value = '';
  buttons[2].onclick();
  assert.equal(articles(elements).length, 1);
  assert.equal(elements.course.disabled, true);
  assert.ok(firstLink(articles(elements)[0]).href.startsWith('./'));

  const remote = await loadPage('sunnylovelyday.github.io');
  const links = articles(remote.elements).map(firstLink);
  assert.ok(links.find(link => link.textContent === '期中 #1.pdf').href.startsWith('./'));
  const zip = links.find(link => link.textContent === '资料 & 答案.zip');
  assert.ok(zip.href.startsWith('https://github.com/sunnylovelyday/database_of_BNUmath/raw/refs/heads/main/'));
  assert.match(zip.href, /%26/);

  const catalog = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'catalog.json'), 'utf8'));
  const current = await loadPage('localhost', catalog);
  const rendered = articles(current.elements).map(firstLink).map(link => link.href).sort();
  const expected = catalog.map(file => './' + file.path.split('/').map(encodeURIComponent).join('/')).sort();
  assert.deepEqual(rendered, expected);
  console.log('Frontend filtering, tree expansion and link tests passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
