import {test} from "node:test";
import assert from "node:assert/strict";
import {parseCSV,analyze} from "./app.js";
test("quoted multiline CSV",()=>assert.equal(parseCSV('title,description\r\n"A, B","line 1\nline 2"').rows[0].description,"line 1\nline 2"));
test("metadata duplicate",()=>assert.equal(analyze(parseCSV("title,description\nA,x\na,y"),"metadata",5,1000).findings.length,2));
test("Studio opportunity",()=>{const r=analyze(parseCSV("Content,Video title,Views,Impressions,Impressions click-through rate (%)\nTotal,,500,10000,3\na,Example,500,10000,3"),"analytics",5,1000);assert.equal(r.findings[0].hypothetical_clicks,200);assert.equal(r.views,500);});
test("invalid CSV and thresholds",()=>{assert.throws(()=>parseCSV('a,b\n"x'));assert.throws(()=>analyze(parseCSV("video_id,impressions,ctr_percent\na,1000,3"),"analytics",0,1000));});
