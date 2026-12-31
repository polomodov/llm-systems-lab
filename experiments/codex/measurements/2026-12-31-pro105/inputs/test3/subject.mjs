const simple = new Map([['\\', '\\'], ['|', '|'], ['n', '\n'], ['t', '\t']]);

function invalid(offset) {
  throw Object.assign(new SyntaxError('Invalid wire record'), { offset });
}

export function decode(text) {
  const fields = [];
  let field = '';
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (c === '|') {
      fields.push(field);
      field = '';
    } else if (c === '\\') {
      const code = text[i + 1];
      if (code === 'x') {
        const digits = text.slice(i + 2, i + 4);
        if (!/^[0-9a-fA-F]{2}$/.test(digits)) invalid(i);
        field += String.fromCharCode(Number.parseInt(digits, 16));
        i += 3;
      } else if (simple.has(code)) {
        field += simple.get(code);
        i++;
      } else {
        invalid(i);
      }
    } else if (c === '\n' || c === '\r') {
      invalid(i);
    } else {
      field += c;
    }
  }
  fields.push(field);
  return fields;
}
