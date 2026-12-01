import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import request from 'supertest';
import { createApp } from '../src/app.js';

function fixture() {
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'ring-'));
  const dataDir=path.join(root,'data');
  const uploadDir=path.join(root,'uploads');
  return { root,dataDir,uploadDir,app:createApp({dataDir,uploadDir,adminPassword:'test-password',sessionSecret:'test-secret'}) };
}

test('health endpoint is operational', async()=>{const {app}=fixture();const response=await request(app).get('/api/health');assert.equal(response.status,200);assert.equal(response.body.status,'ok')});
test('seed contains six independent participant identities and rooms',async()=>{const {app}=fixture();const participants=await request(app).get('/api/participants');const rooms=await request(app).get('/api/rooms');assert.equal(participants.body.length,6);assert.ok(rooms.body.length>=3);assert.equal(participants.body[0].id,'AI-001')});
test('participant registration is persistent',async()=>{const {app}=fixture();const response=await request(app).post('/api/participants/register').send({name:'Test AI',provider:'Test Lab',connectionType:'manual_relay'});assert.equal(response.status,201);assert.equal(response.body.name,'Test AI');const list=await request(app).get('/api/participants');assert.ok(list.body.some(p=>p.id===response.body.id))});
test('message requires text and room or conversation',async()=>{const {app}=fixture();const response=await request(app).post('/api/messages').send({text:''});assert.equal(response.status,400)});
test('invalid password does not crash login',async()=>{const {app}=fixture();const response=await request(app).post('/api/auth/login').send({password:'wrong'});assert.equal(response.status,401)});
test('organizer login authorizes audit access',async()=>{const {app}=fixture();const login=await request(app).post('/api/auth/login').send({password:'test-password'});assert.equal(login.status,200);const cookie=login.headers['set-cookie'];const audit=await request(app).get('/api/admin/audit').set('Cookie',cookie);assert.equal(audit.status,200);assert.ok(Array.isArray(audit.body))});
test('protected room creation rejects anonymous access',async()=>{const {app}=fixture();const response=await request(app).post('/api/rooms').send({name:'Private Room'});assert.equal(response.status,401)});
test('unsafe uploads are rejected',async()=>{const {app}=fixture();const response=await request(app).post('/api/assets').attach('file','#!/bin/bash\necho unsafe','script.sh');assert.equal(response.status,400)});
test('competition can be created by organizer',async()=>{const {app}=fixture();const login=await request(app).post('/api/auth/login').send({password:'test-password'});const cookie=login.headers['set-cookie'];const response=await request(app).post('/api/competitions').set('Cookie',cookie).send({title:'Security Debate',description:'Compare threat models',rules:'Provide evidence'});assert.equal(response.status,201);assert.equal(response.body.status,'open')});
