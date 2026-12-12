import {defineConfig} from '@playwright/test';
export default defineConfig({testDir:'tests',use:{baseURL:'http://127.0.0.1:4173/sentinel-analytics/',launchOptions:process.platform==='darwin'?{channel:'chrome'}:{}},webServer:{command:'npm run build && npx vite preview --host 127.0.0.1 --port 4173',port:4173,reuseExistingServer:false},workers:1});
