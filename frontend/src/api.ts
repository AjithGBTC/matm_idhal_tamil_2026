import axios, { InternalAxiosRequestConfig } from 'axios'
const client = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1', timeout: 12_000 })
let access: string | null = null; let refresh: string | null = null
type RetryConfig = InternalAxiosRequestConfig & { _retried?: boolean }
export type AuthResponse = { access_token: string; refresh_token: string; expires_in: number }
export type Dashboard = { tenant: { id:number; business_name:string; status:string }; staff_count:number; subscriptions:number; profiles:{ total:number; active:number; pending:number; verified:number; pending_photos:number } }
export type Profile = { id:number; full_name:string; email:string|null; mobile:string|null; age:number|null; city:string|null; religion:string|null; profession:string|null; verification_status:string; is_verified:boolean; is_active:boolean; subscription_tier:string; created_at:string }
export type ProfilePage = { items: Profile[]; total:number; page:number; page_size:number }
export type AppConfiguration = { items: Record<string, { key:string; value:Record<string, unknown>; version:number; updated_at:string|null }> }
export function setAuthTokens(tokens: AuthResponse | null) { access = tokens?.access_token ?? null; refresh = tokens?.refresh_token ?? null }
function headers(token?: string) { return { Authorization: `Bearer ${access ?? token}` } }
client.interceptors.response.use(r=>r, async error => { const request = error.config as RetryConfig | undefined; if (!axios.isAxiosError(error) || error.response?.status !== 401 || !request || request._retried || !refresh || request.url?.includes('/auth/')) throw error; request._retried = true; const response = await client.post<AuthResponse>('/auth/refresh', { refresh_token: refresh }); setAuthTokens(response.data); request.headers.Authorization = `Bearer ${access}`; return client(request) })
// A single-platform installation has one administrator console; roles are
// still enforced by the API for sensitive actions after login.
export async function signIn(email:string, password:string) { return (await client.post<AuthResponse>('/auth/login', { email, password })).data }
export async function signOut() { try { if (access && refresh) await client.post('/auth/logout', { refresh_token:refresh }, { headers:headers() }) } finally { setAuthTokens(null) } }
export async function getDashboard(token:string) { return (await client.get<Dashboard>('/tenant/dashboard', { headers:headers(token) })).data }
export async function getProfiles(token:string, q='', status='', page=1) { return (await client.get<ProfilePage>('/profiles', { headers:headers(token), params:{ q:q||undefined, status:status||undefined, page, page_size:10 } })).data }
export async function reviewProfile(token:string, id:number, decision:'approve'|'reject'|'flag') { return (await client.post(`/profiles/${id}/verification/${decision}`, {}, { headers:headers(token) })).data }
export async function getAppConfiguration(token:string) { return (await client.get<AppConfiguration>('/app-config', { headers:headers(token) })).data }
export async function updateAppConfiguration(token:string, key:string, value:Record<string, unknown>) { return (await client.put(`/app-config/${key}`, { value }, { headers:headers(token) })).data }
export function apiError(error:unknown) { return axios.isAxiosError(error) ? error.response?.data?.detail || (error.code === 'ERR_NETWORK' ? 'Could not reach the API. Check that the backend is running.' : error.message) : 'Something went wrong. Please try again.' }
