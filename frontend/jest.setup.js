// Learn more: https://github.com/testing-library/jest-dom
import '@testing-library/jest-dom'

// Polyfill TextEncoder/TextDecoder for Node.js environment
import { TextEncoder, TextDecoder } from 'util';
global.TextEncoder = TextEncoder;
global.TextDecoder = TextDecoder;

// Polyfill ReadableStream for Node.js environment
import { ReadableStream } from 'stream/web';
global.ReadableStream = ReadableStream;

// Mock scrollIntoView
Element.prototype.scrollIntoView = jest.fn();
