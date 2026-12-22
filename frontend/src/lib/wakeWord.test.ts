import { describe, expect, it } from 'vitest';
import { DEFAULT_WAKE_WORD, stripWakeWord, wakeWordRegex } from './wakeWord';

describe('wake word', () => {
  it('defaults to Ved', () => {
    expect(DEFAULT_WAKE_WORD).toBe('Ved');
    expect(wakeWordRegex().test('Hey Ved, what time is it')).toBe(true);
  });

  it('accepts common mishearings of the default word', () => {
    for (const heard of ['okay veds', 'Vedd, lights on', 'veed what is up']) {
      expect(wakeWordRegex('Ved').test(heard)).toBe(true);
    }
  });

  it('does not fire on look-alike words', () => {
    expect(wakeWordRegex().test('open the fridge')).toBe(false);
    expect(wakeWordRegex().test('Hey Friday, what time is it')).toBe(false);
  });

  it('supports a custom word and escapes regex characters', () => {
    expect(wakeWordRegex('computer').test('Computer, lights on')).toBe(true);
    expect(wakeWordRegex('a.b').test('axb')).toBe(false);
    expect(wakeWordRegex('hey buddy').test('hey   buddy do this')).toBe(true);
  });

  it('removes the wake word from the question', () => {
    expect(stripWakeWord('Hey Ved, what time is it?')).toBe('what time is it?');
    expect(stripWakeWord('what time is it?', 'Ved')).toBe('what time is it?');
  });
});
