import assert from 'node:assert/strict';
import { project } from './src/project.mjs';

assert.deepEqual(project(['id,name\n5,Otter'], [['name', 0]]), [['Otter']]);
const parts = ['name,name,note\r', '\nA,B,"wet, cold"\n'];
assert.deepEqual(project(parts, [['name', 0], ['name', 1], ['note', 0]]), [['A', 'B', 'wet, cold']]);
