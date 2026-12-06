import axios, { InternalAxiosRequestConfig } from 'axios'

export function getApiBaseUrl(): string {
  const custom = localStorage.getItem('api_base_url')
  if (custom && custom.trim()) return custom.trim()
  if (import.meta.env.VITE_API_BASE_URL) return import.meta.env.VITE_API_BASE_URL
  if (typeof window !== 'undefined' && window.location.hostname !== 'localhost' && window.location.hostname !== '127.0.0.1') {
    return `${window.location.origin}/api/v1`
  }
  return 'http://127.0.0.1:8000/api/v1'
}

export function setApiBaseUrl(url: string) {
  let clean = url.trim().replace(/\/+$/, '')
  if (clean && !clean.endsWith('/api/v1') && !clean.endsWith('/api/v1/')) {
    clean = clean.endsWith('/api') ? `${clean}/v1` : `${clean}/api/v1`
  }
  localStorage.setItem('api_base_url', clean)
  client.defaults.baseURL = clean
}

const client = axios.create({
  baseURL: getApiBaseUrl(),
  timeout: 60_000,
})

client.interceptors.request.use(config => {
  config.baseURL = getApiBaseUrl()
  return config
})

let access: string | null = null
let refresh: string | null = null
const AUTH_STORAGE_KEY = 'matm_admin_auth'

type RetryConfig = InternalAxiosRequestConfig & { _retried?: boolean; _networkRetryCount?: number }

export type AuthResponse = { access_token: string; refresh_token: string; expires_in: number }

export type Dashboard = {
  tenant: { id: number; business_name: string; status: string }
  staff_count: number
  subscriptions: number
  profiles: { total: number; active: number; pending: number; verified: number; pending_photos: number }
}

export type Profile = {
  id: number
  matrimony_id?: string | null
  full_name: string
  gender?: string | null
  email?: string | null
  mobile?: string | null
  age?: number | null
  height_cm?: number | null
  weight?: string | null
  marital_status?: string | null
  mother_tongue?: string | null
  profile_created_by?: string | null
  religion?: string | null
  community?: string | null
  sub_community?: string | null
  caste?: string | null
  native_district?: string | null
  education?: string | null
  college?: string | null
  profession?: string | null
  company?: string | null
  employment_type?: string | null
  work_location?: string | null
  annual_income?: string | null
  income_paise?: number | null
  country?: string | null
  state?: string | null
  district?: string | null
  taluk?: string | null
  native_place?: string | null
  current_location?: string | null
  city?: string | null
  father_name?: string | null
  father_occupation?: string | null
  mother_name?: string | null
  mother_occupation?: string | null
  brothers_count?: number | null
  sisters_count?: number | null
  family_type?: string | null
  family_status?: string | null
  family_values?: string | null
  food_habits?: string | null
  smoking_habits?: string | null
  drinking_habits?: string | null
  hobbies?: string[]
  interests?: string[]
  about_me?: string | null
  partner_expectations?: string | null
  profile_photo?: string | null
  photos_list?: string[]
  primary_photo_index?: number | null
  photo_privacy?: string | null
  rasi?: string | null
  nakshatra?: string | null
  padham?: string | null
  lagnam?: string | null
  dosham?: string | null
  birth_time?: string | null
  birth_place?: string | null
  jathagam_image_url?: string | null
  horoscope_pdf_url?: string | null
  is_active: boolean
  is_verified: boolean
  is_premium: boolean
  verification_status: string
  subscription_tier: string
  contact_views_remaining: number
  compatibility_percentage?: number | null
  profile_completion_percentage?: number | null
  profile_views_count?: number | null
  interest_received_count?: number | null
  created_at: string
  updated_at?: string | null
}

export type ProfilePage = { items: Profile[]; total: number; page: number; page_size: number }

export type ProfileFilterParams = {
  q?: string
  gender?: string
  status?: string
  religion?: string
  caste?: string
  district?: string
  education?: string
  profession?: string
  marital_status?: string
  annual_income?: string
  rasi?: string
  nakshatra?: string
  subscription_tier?: string
  age_min?: number
  age_max?: number
  is_verified?: boolean
  is_premium?: boolean
  page?: number
  page_size?: number
}

export type MasterDropdown = {
  id: number
  category: string
  code: string
  label: string
  display_order: number
  is_active: boolean
  created_at: string
}

export type MasterCategoryMap = Record<string, MasterDropdown[]>

export type SubscriptionPlanItem = {
  id: number
  code: string
  name: string
  price_str: string
  price_paise: number
  duration_str: string
  duration_days: number
  description?: string | null
  features: string[]
  contact_unlock_limit: number
  interest_limit: number
  is_popular: boolean
  badge_text?: string | null
  is_active: boolean
  created_at: string
}

export type ProfileUnlockPurchase = {
  id: number
  buyer_profile_id: number
  target_profile_id: number
  amount_paise: number
  payment_reference: string
  status: string
  created_at: string
}

export type MatrimonyEvent = {
  id: number
  title: string
  category: string
  description?: string | null
  event_date: string
  event_time: string
  venue: string
  district: string
  image_url?: string | null
  entry_fee: number
  is_active: boolean
  created_at: string
}

export type Astrologer = {
  id: number
  name: string
  title: string
  experience_years: number
  languages: string[]
  rating: number
  review_count: number
  fee_per_consultation: number
  photo_url?: string | null
  available_slots: string[]
  is_active: boolean
  created_at: string
}

export type AppConfiguration = { items: Record<string, { key: string; value: Record<string, unknown>; version: number; updated_at: string | null }> }

export function setAuthTokens(tokens: AuthResponse | null) {
  access = tokens?.access_token ?? null
  refresh = tokens?.refresh_token ?? null
  if (tokens) localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(tokens))
  else localStorage.removeItem(AUTH_STORAGE_KEY)
}

export function getStoredAuthTokens(): AuthResponse | null {
  try {
    const raw = localStorage.getItem(AUTH_STORAGE_KEY)
    if (!raw) return null
    const tokens = JSON.parse(raw) as AuthResponse
    return tokens.access_token && tokens.refresh_token ? tokens : null
  } catch {
    localStorage.removeItem(AUTH_STORAGE_KEY)
    return null
  }
}

function headers(token?: string) {
  return { Authorization: `Bearer ${access ?? token}` }
}

client.interceptors.response.use(
  r => r,
  async error => {
    const request = error.config as RetryConfig | undefined
    if (axios.isAxiosError(error) && request) {
      const isNetworkErr = error.code === 'ERR_NETWORK' || error.code === 'ECONNABORTED' || !error.response
      const retryCount = request._networkRetryCount || 0
      if (isNetworkErr && retryCount < 2 && !request.url?.includes('/auth/login')) {
        request._networkRetryCount = retryCount + 1
        await new Promise(resolve => setTimeout(resolve, 3000))
        return client(request)
      }

      if (error.response?.status === 401 && !request._retried && refresh && !request.url?.includes('/auth/')) {
        request._retried = true
        const response = await client.post<AuthResponse>('/auth/refresh', { refresh_token: refresh })
        setAuthTokens(response.data)
        request.headers.Authorization = `Bearer ${access}`
        return client(request)
      }
    }
    throw error
  }
)

export async function signIn(email: string, password: string) {
  return (await client.post<AuthResponse>('/auth/login', { email, password })).data
}

export async function signOut() {
  try {
    if (access && refresh) await client.post('/auth/logout', { refresh_token: refresh }, { headers: headers() })
  } finally {
    setAuthTokens(null)
  }
}

export async function getDashboard(token: string) {
  return (await client.get<Dashboard>('/tenant/dashboard', { headers: headers(token) })).data
}

export async function getProfiles(token: string, params: ProfileFilterParams = {}) {
  return (await client.get<ProfilePage>('/profiles', { headers: headers(token), params })).data
}

export async function getProfileDetail(token: string, id: number) {
  return (await client.get<Profile>(`/profiles/${id}`, { headers: headers(token) })).data
}

export async function createProfile(token: string, data: Partial<Profile>) {
  return (await client.post<Profile>('/profiles', data, { headers: headers(token) })).data
}

export async function updateProfile(token: string, id: number, data: Partial<Profile>) {
  return (await client.patch<Profile>(`/profiles/${id}`, data, { headers: headers(token) })).data
}

export async function deleteProfile(token: string, id: number) {
  return (await client.delete(`/profiles/${id}`, { headers: headers(token) })).data
}

export async function reviewProfile(token: string, id: number, decision: 'approve' | 'reject' | 'flag') {
  return (await client.post(`/profiles/${id}/verification/${decision}`, {}, { headers: headers(token) })).data
}

// Master Dropdowns CRUD
export async function getMasterDropdowns(token: string) {
  return (await client.get<MasterCategoryMap>('/master-data', { headers: headers(token) })).data
}

export async function addMasterItem(token: string, category: string, code: string, label: string, display_order = 0) {
  return (await client.post<MasterDropdown>('/master-data', { category, code, label, display_order, is_active: true }, { headers: headers(token) })).data
}

export async function updateMasterItem(token: string, id: number, payload: Partial<MasterDropdown>) {
  return (await client.put<MasterDropdown>(`/master-data/${id}`, payload, { headers: headers(token) })).data
}

export async function deleteMasterItem(token: string, id: number) {
  return (await client.delete(`/master-data/${id}`, { headers: headers(token) })).data
}

// Subscription Plans CRUD
export async function getSubscriptionPlans(token: string) {
  return (await client.get<SubscriptionPlanItem[]>('/subscription-plans', { headers: headers(token) })).data
}

export async function createSubscriptionPlan(token: string, plan: Partial<SubscriptionPlanItem>) {
  return (await client.post<SubscriptionPlanItem>('/subscription-plans', plan, { headers: headers(token) })).data
}

export async function updateSubscriptionPlan(token: string, id: number, plan: Partial<SubscriptionPlanItem>) {
  return (await client.put<SubscriptionPlanItem>(`/subscription-plans/${id}`, plan, { headers: headers(token) })).data
}

export async function deleteSubscriptionPlan(token: string, id: number) {
  return (await client.delete(`/subscription-plans/${id}`, { headers: headers(token) })).data
}

export async function assignSubscriptionPlan(token: string, profileId: number, planType: string, durationDays: number, contactViews: number) {
  return (await client.post(`/subscription-plans/assign/${profileId}`, { plan_type: planType, duration_days: durationDays, contact_views: contactViews }, { headers: headers(token) })).data
}

// Single Profile Unlock Purchases
export async function getProfilePurchases(token: string) {
  return (await client.get<ProfileUnlockPurchase[]>('/profile-purchases', { headers: headers(token) })).data
}

export async function purchaseProfileUnlock(token: string, buyerProfileId: number, targetProfileId: number, amountPaise = 49900, paymentReference = 'WEB_ADMIN_MANUAL') {
  return (await client.post<ProfileUnlockPurchase>('/profile-purchases/unlock', { buyer_profile_id: buyerProfileId, target_profile_id: targetProfileId, amount_paise: amountPaise, payment_reference: paymentReference }, { headers: headers(token) })).data
}

// Events CRUD
export async function getEvents(token: string) {
  return (await client.get<MatrimonyEvent[]>('/events', { headers: headers(token) })).data
}

export async function createEvent(token: string, event: Partial<MatrimonyEvent>) {
  return (await client.post<MatrimonyEvent>('/events', event, { headers: headers(token) })).data
}

export async function updateEvent(token: string, id: number, event: Partial<MatrimonyEvent>) {
  return (await client.put<MatrimonyEvent>(`/events/${id}`, event, { headers: headers(token) })).data
}

export async function deleteEvent(token: string, id: number) {
  return (await client.delete(`/events/${id}`, { headers: headers(token) })).data
}

// Astrologers CRUD
export async function getAstrologers(token: string) {
  return (await client.get<Astrologer[]>('/astrologers', { headers: headers(token) })).data
}

export async function createAstrologer(token: string, astrologer: Partial<Astrologer>) {
  return (await client.post<Astrologer>('/astrologers', astrologer, { headers: headers(token) })).data
}

export async function updateAstrologer(token: string, id: number, astrologer: Partial<Astrologer>) {
  return (await client.put<Astrologer>(`/astrologers/${id}`, astrologer, { headers: headers(token) })).data
}

export async function deleteAstrologer(token: string, id: number) {
  return (await client.delete(`/astrologers/${id}`, { headers: headers(token) })).data
}

export async function getAppConfiguration(token: string) {
  return (await client.get<AppConfiguration>('/app-config', { headers: headers(token) })).data
}

export async function updateAppConfiguration(token: string, key: string, value: Record<string, unknown>) {
  return (await client.put(`/app-config/${key}`, { value }, { headers: headers(token) })).data
}

export function apiError(error: unknown) {
  if (axios.isAxiosError(error)) {
    if (error.response?.data?.detail) return error.response.data.detail
    if (error.code === 'ERR_NETWORK' || error.code === 'ECONNABORTED' || !error.response) {
      return `Could not reach the API at ${getApiBaseUrl()}. Check that the backend is running or warming up (Render cold-start takes ~45s).`
    }
    return error.message
  }
  return 'Something went wrong. Please try again.'
}
