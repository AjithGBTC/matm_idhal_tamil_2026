import { useEffect, useState } from 'react'
import { NavLink, Route, Routes } from 'react-router-dom'
import {
  Bell,
  Calendar,
  Check,
  ChevronRight,
  CreditCard,
  Database,
  Edit2,
  Eye,
  HeartHandshake,
  Key,
  LayoutDashboard,
  LogOut,
  Plus,
  RotateCw,
  Server,
  ShieldCheck,
  Trash2,
  UserCheck,
  UserPlus,
  Users,
  X,
} from 'lucide-react'
import Login from './Login'
import {
  addMasterItem,
  apiError,
  AppConfiguration,
  Astrologer,
  createProfile,
  createSubscriptionPlan,
  Dashboard,
  deleteAstrologer,
  deleteEvent,
  deleteMasterItem,
  deleteProfile,
  deleteSubscriptionPlan,
  getApiBaseUrl,
  getAppConfiguration,
  getAstrologers,
  getDashboard,
  getEvents,
  getStoredAuthTokens,
  getMasterDropdowns,
  getProfilePurchases,
  getProfiles,
  getSubscriptionPlans,
  MasterCategoryMap,
  MatrimonyEvent,
  Profile,
  ProfileFilterParams,
  ProfilePage,
  ProfileUnlockPurchase,
  purchaseProfileUnlock,
  reviewProfile,
  setApiBaseUrl,
  setAuthTokens,
  signOut,
  SubscriptionPlanItem,
  updateAppConfiguration,
  updateProfile,
  updateSubscriptionPlan,
} from './api'

const links = [
  ['Dashboard', '/', LayoutDashboard],
  ['Profiles Hub', '/profiles', Users],
  ['Verification Queue', '/verification', UserCheck],
  ['Subscription Plans', '/subscription-plans', CreditCard],
  ['Profile Unlocks', '/profile-unlocks', Key],
  ['Master Data Dropdowns', '/master-data', Database],
  ['Business Flow', '/business-flow', Calendar],
  ['App Controls', '/configuration', ShieldCheck],
] as const

const label = (s: string) => s.replace(/_/g, ' ')

export default function App() {
  const [token, setToken] = useState<string | null>(() => {
    const saved = getStoredAuthTokens()
    if (saved) setAuthTokens(saved)
    return saved?.access_token ?? null
  })
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [error, setError] = useState('')
  const [refreshing, setRefreshing] = useState(false)
  const [lastUpdated, setLastUpdated] = useState<Date | null>(null)
  const [showApiConfig, setShowApiConfig] = useState(false)
  const [apiUrlInput, setApiUrlInput] = useState(getApiBaseUrl())

  const loadBase = async () => {
    if (!token) return
    setRefreshing(true)
    try {
      const d = await getDashboard(token)
      setDashboard(d)
      setError('')
      setLastUpdated(new Date())
    } catch (e) {
      setError(apiError(e))
    } finally {
      setRefreshing(false)
    }
  }

  useEffect(() => {
    loadBase()
  }, [token])

  if (!token) return <Login onLogin={t => { setAuthTokens(t); setToken(t.access_token) }} />

  return (
    <div className="shell">
      <aside>
        <div className="brand">
          <HeartHandshake />
          <span>
            MM TM <b>Matrimony</b>
            <small>ADMIN CONTROL CENTER</small>
          </span>
        </div>
        <nav>
          {links.map(([name, path, Icon]) => (
            <NavLink key={path} to={path}>
              <Icon size={17} />
              <span>{name}</span>
            </NavLink>
          ))}
        </nav>
        <button className="signout" onClick={async () => { await signOut(); setToken(null) }}>
          <LogOut size={17} />
          <span>Sign out</span>
        </button>
      </aside>

      <main>
        <header>
          <div>
            <span className="crumb">
              Matrimony Admin <ChevronRight size={13} /> Control Panel
            </span>
            <h2>{dashboard?.tenant.business_name || 'Matrimony Dashboard'}</h2>
          </div>
          <div className="admin">
            <button className="refresh-button" type="button" onClick={loadBase} disabled={refreshing} title="Refresh dashboard data">
              <RotateCw size={16} className={refreshing ? 'spin' : ''} />
              <span>{refreshing ? 'Refreshing' : 'Refresh'}</span>
            </button>
            <div className="notification-dot" title="Notifications"><Bell size={18} /></div>
            <div className="admin-copy">
              <span>Administrator Portal</span>
              <small>{lastUpdated ? `Updated ${lastUpdated.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}` : 'Connecting to workspace'}</small>
            </div>
          </div>
        </header>

        {error && (
          <div className="error banner" style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
              <span>{error}</span>
              <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                <button
                  type="button"
                  className="secondary"
                  style={{ padding: '4px 10px', fontSize: '12px' }}
                  onClick={loadBase}
                >
                  <RotateCw size={13} /> Retry
                </button>
                <button
                  type="button"
                  className="secondary"
                  style={{ padding: '4px 10px', fontSize: '12px' }}
                  onClick={() => setShowApiConfig(!showApiConfig)}
                >
                  <Server size={13} /> Config API
                </button>
              </div>
            </div>
            {showApiConfig && (
              <div style={{ display: 'flex', gap: '8px', alignItems: 'center', paddingTop: '8px', borderTop: '1px solid #f2c7c7' }}>
                <input
                  type="url"
                  value={apiUrlInput}
                  onChange={e => setApiUrlInput(e.target.value)}
                  placeholder="https://your-backend.onrender.com/api/v1"
                  style={{ flex: 1, padding: '6px 10px', fontSize: '12px', borderRadius: '6px', border: '1px solid #d4a5a5' }}
                />
                <button
                  type="button"
                  className="primary"
                  style={{ padding: '6px 12px', fontSize: '12px' }}
                  onClick={() => {
                    setApiBaseUrl(apiUrlInput)
                    setError('')
                    loadBase()
                  }}
                >
                  Save & Retry
                </button>
              </div>
            )}
          </div>
        )}

        <Routes>
          <Route path="/" element={<DashboardView dashboard={dashboard} loading={refreshing && !dashboard} onRefresh={loadBase} />} />
          <Route path="/profiles" element={<ProfilesView token={token} onError={setError} />} />
          <Route path="/verification" element={<VerificationQueueView token={token} onError={setError} />} />
          <Route path="/subscription-plans" element={<SubscriptionPlansView token={token} onError={setError} />} />
          <Route path="/profile-unlocks" element={<ProfileUnlocksView token={token} onError={setError} />} />
          <Route path="/master-data" element={<MasterDataView token={token} onError={setError} />} />
          <Route path="/business-flow" element={<BusinessFlowView token={token} onError={setError} />} />
          <Route path="/configuration" element={<ConfigurationView token={token} onError={setError} />} />
          <Route path="*" element={<DashboardView dashboard={dashboard} loading={refreshing && !dashboard} onRefresh={loadBase} />} />
        </Routes>
      </main>
    </div>
  )
}

/* 1. DASHBOARD VIEW */
function DashboardView({ dashboard, loading, onRefresh }: { dashboard: Dashboard | null; loading: boolean; onRefresh: () => void }) {
  const stats = dashboard?.profiles
  const cards = [
    ['Total Registered Profiles', stats?.total, Users],
    ['Active Members', stats?.active, UserCheck],
    ['Pending Verification', stats?.pending, ShieldCheck],
    ['Photo Verification Queue', stats?.pending_photos, Bell],
    ['Verified Profiles', stats?.verified, Check],
    ['Admin Staff', dashboard?.staff_count, Users],
  ] as const

  return (
    <>
      <div className="hero">
        <div>
          <span className="eyebrow">SYSTEM OVERVIEW</span>
          <h1>Welcome, Administrator</h1>
          <p>One calm, capable workspace for your members, approvals, plans and day-to-day operations.</p>
        </div>
        <button className="hero-refresh" type="button" onClick={onRefresh} disabled={loading}>
          <RotateCw size={16} className={loading ? 'spin' : ''} /> {loading ? 'Loading workspace' : 'Refresh overview'}
        </button>
      </div>

      <section className="cards">
        {cards.map(([name, value, Icon]) => (
          <article key={name}>
            <span>
              <Icon size={18} />
            </span>
            <small>{name}</small>
            <strong>{loading ? '—' : value ?? '—'}</strong>
            <em>{name.includes('Pending') || name.includes('Queue') ? 'Action required' : 'Current count'}</em>
          </article>
        ))}
      </section>

      <div className="module" style={{ marginTop: 24 }}>
        <div className="section-head">
          <div>
            <span className="eyebrow">QUICK CONTROLS</span>
            <h3>Key System Operations</h3>
          </div>
        </div>
        <p style={{ color: '#6d7d74', marginTop: 8 }}>
          Use the left navigation sidebar to manage member profiles with multi-filtering, edit dropdown lookup masters (caste, religion, rasi, nakshatra), setup subscription plans, and process pay-per-profile unlock payments.
        </p>
      </div>
    </>
  )
}

/* 2. PROFILES HUB WITH MULTI-FILTERING & DETAIL MODAL */
function ProfilesView({ token, onError }: { token: string; onError: (msg: string) => void }) {
  const [profiles, setProfiles] = useState<ProfilePage | null>(null)
  const [filters, setFilters] = useState<ProfileFilterParams>({ page: 1, page_size: 10 })
  const [busy, setBusy] = useState<number | null>(null)

  // Modals & Detail State
  const [selectedProfile, setSelectedProfile] = useState<Profile | null>(null)
  const [showAddModal, setShowAddModal] = useState(false)
  const [showEditModal, setShowEditModal] = useState<Profile | null>(null)
  const [showUnlockModal, setShowUnlockModal] = useState<Profile | null>(null)
  const [unlockBuyerId, setUnlockBuyerId] = useState('')

  const load = async () => {
    try {
      const data = await getProfiles(token, filters)
      setProfiles(data)
    } catch (e) {
      onError(apiError(e))
    }
  }

  useEffect(() => {
    load()
  }, [filters])

  const handleReview = async (id: number, decision: 'approve' | 'reject' | 'flag') => {
    setBusy(id)
    try {
      await reviewProfile(token, id, decision)
      await load()
    } catch (e) {
      onError(apiError(e))
    } finally {
      setBusy(null)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this profile?')) return
    setBusy(id)
    try {
      await deleteProfile(token, id)
      if (selectedProfile?.id === id) setSelectedProfile(null)
      await load()
    } catch (e) {
      onError(apiError(e))
    } finally {
      setBusy(null)
    }
  }

  const handleUnlockProfile = async () => {
    if (!showUnlockModal || !unlockBuyerId) return
    try {
      await purchaseProfileUnlock(token, parseInt(unlockBuyerId), showUnlockModal.id)
      alert(`Profile ${showUnlockModal.full_name} successfully unlocked for Buyer #${unlockBuyerId}!`)
      setShowUnlockModal(null)
      setUnlockBuyerId('')
    } catch (e) {
      onError(apiError(e))
    }
  }

  return (
    <section className="table-card">
      <div className="section-head">
        <div>
          <span className="eyebrow">FULL PROFILE MANAGEMENT</span>
          <h1>Member Profiles Directory</h1>
          <p>{profiles?.total || 0} profile(s) found with current multi-filter criteria</p>
        </div>
        <button className="primary" onClick={() => setShowAddModal(true)}>
          <UserPlus size={16} /> Add New Profile
        </button>
      </div>

      {/* Multi-Parameter Filter Toolbar */}
      <div className="filter-bar">
        <input
          placeholder="Search ID, Name, Email or Phone"
          value={filters.q || ''}
          onChange={e => setFilters(f => ({ ...f, q: e.target.value, page: 1 }))}
        />
        <select value={filters.gender || 'All'} onChange={e => setFilters(f => ({ ...f, gender: e.target.value, page: 1 }))}>
          <option value="All">All Genders</option>
          <option value="Bride">Bride (Female)</option>
          <option value="Groom">Groom (Male)</option>
        </select>
        <select value={filters.religion || 'All'} onChange={e => setFilters(f => ({ ...f, religion: e.target.value, page: 1 }))}>
          <option value="All">All Religions</option>
          <option value="Hindu">Hindu</option>
          <option value="Christian">Christian</option>
          <option value="Muslim">Muslim</option>
          <option value="Jain">Jain</option>
          <option value="Sikh">Sikh</option>
        </select>
        <input
          placeholder="Filter Caste / Community"
          value={filters.caste || ''}
          onChange={e => setFilters(f => ({ ...f, caste: e.target.value, page: 1 }))}
        />
        <input
          placeholder="Filter District"
          value={filters.district || ''}
          onChange={e => setFilters(f => ({ ...f, district: e.target.value, page: 1 }))}
        />
        <select value={filters.status || 'All'} onChange={e => setFilters(f => ({ ...f, status: e.target.value, page: 1 }))}>
          <option value="All">All Verification Statuses</option>
          <option value="pending">Pending</option>
          <option value="approved">Approved</option>
          <option value="rejected">Rejected</option>
          <option value="flagged">Flagged</option>
        </select>
        <select value={filters.subscription_tier || 'All'} onChange={e => setFilters(f => ({ ...f, subscription_tier: e.target.value, page: 1 }))}>
          <option value="All">All Subscription Tiers</option>
          <option value="free">Free Starter</option>
          <option value="silver">Silver Classic</option>
          <option value="gold">Gold Premium</option>
          <option value="diamond">VIP Diamond</option>
        </select>
      </div>

      {/* Profiles Table */}
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>MEMBER PROFILE</th>
              <th>GENDER / AGE</th>
              <th>RELIGION & CASTE</th>
              <th>DISTRICT & LOCATION</th>
              <th>PROFESSION</th>
              <th>PLAN</th>
              <th>STATUS</th>
              <th>ACTIONS</th>
            </tr>
          </thead>
          <tbody>
            {(profiles?.items || []).map(p => (
              <tr key={p.id}>
                <td>
                  <b>{p.full_name}</b>
                  <small>{p.matrimony_id || `MMTM-${p.id.toString().padStart(5, '0')}`} · {p.mobile || p.email || 'No contact'}</small>
                </td>
                <td>{p.gender || 'Bride'}<small>{p.age ? `${p.age} yrs` : '—'}</small></td>
                <td>{p.religion || 'Hindu'}<small>{p.caste || p.community || 'Not specified'}</small></td>
                <td>{p.district || p.city || '—'}<small>{p.state || 'Tamil Nadu'}</small></td>
                <td>{p.profession || '—'}<small>{p.annual_income || ''}</small></td>
                <td><span className="plan">{label(p.subscription_tier)}</span></td>
                <td><span className={`status ${p.verification_status}`}>{p.verification_status}</span></td>
                <td>
                  <div className="row-actions">
                    <button title="View Full Details" onClick={() => setSelectedProfile(p)}>
                      <Eye size={16} />
                    </button>
                    <button title="Unlock Profile Access" onClick={() => setShowUnlockModal(p)}>
                      <Key size={16} />
                    </button>
                    <button title="Edit Profile" onClick={() => setShowEditModal(p)}>
                      <Edit2 size={16} />
                    </button>
                    <button title="Approve" disabled={busy === p.id} onClick={() => handleReview(p.id, 'approve')}>
                      <Check size={16} />
                    </button>
                    <button title="Flag" disabled={busy === p.id} onClick={() => handleReview(p.id, 'flag')}>
                      <ShieldCheck size={16} />
                    </button>
                    <button title="Delete" className="danger-btn" disabled={busy === p.id} onClick={() => handleDelete(p.id)}>
                      <Trash2 size={16} />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!profiles?.items.length && <div className="empty">No profiles match the selected multi-filter options.</div>}
      </div>

      {/* FULL PROFILE DETAIL MODAL */}
      {selectedProfile && (
        <FullProfileModal
          profile={selectedProfile}
          onClose={() => setSelectedProfile(null)}
          onEdit={() => { setShowEditModal(selectedProfile); setSelectedProfile(null) }}
        />
      )}

      {/* ADD PROFILE MODAL */}
      {showAddModal && (
        <ProfileFormModal
          title="Add New Member Profile"
          token={token}
          onClose={() => setShowAddModal(false)}
          onSaved={() => { setShowAddModal(false); load() }}
          onError={onError}
        />
      )}

      {/* EDIT PROFILE MODAL */}
      {showEditModal && (
        <ProfileFormModal
          title={`Edit Profile #${showEditModal.id} - ${showEditModal.full_name}`}
          profile={showEditModal}
          token={token}
          onClose={() => setShowEditModal(null)}
          onSaved={() => { setShowEditModal(null); load() }}
          onError={onError}
        />
      )}

      {/* INDIVIDUAL UNLOCK PURCHASES MODAL */}
      {showUnlockModal && (
        <div className="modal-overlay">
          <div className="modal-content" style={{ maxWidth: 460 }}>
            <div className="modal-head">
              <h2>Pay / Unlock Individual Profile View</h2>
              <button className="modal-close" onClick={() => setShowUnlockModal(null)}><X size={18} /></button>
            </div>
            <p>Grant full profile access for <b>{showUnlockModal.full_name}</b> ({showUnlockModal.matrimony_id || `MMTM-${showUnlockModal.id}`}) to a buyer member.</p>
            <div className="form-group" style={{ margin: '20px 0' }}>
              <label>Buyer Profile ID</label>
              <input
                placeholder="Enter Buyer Profile ID (e.g. 1)"
                value={unlockBuyerId}
                onChange={e => setUnlockBuyerId(e.target.value)}
              />
            </div>
            <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
              <button className="secondary" onClick={() => setShowUnlockModal(null)}>Cancel</button>
              <button className="primary" onClick={handleUnlockProfile}>Unlock & Pay ₹499</button>
            </div>
          </div>
        </div>
      )}
    </section>
  )
}

/* 3. VERIFICATION QUEUE VIEW */
function VerificationQueueView({ token, onError }: { token: string; onError: (msg: string) => void }) {
  const [profiles, setProfiles] = useState<ProfilePage | null>(null)
  const [busy, setBusy] = useState<number | null>(null)

  const load = async () => {
    try {
      const data = await getProfiles(token, { status: 'pending', page: 1, page_size: 50 })
      setProfiles(data)
    } catch (e) {
      onError(apiError(e))
    }
  }

  useEffect(() => {
    load()
  }, [])

  const review = async (id: number, decision: 'approve' | 'reject' | 'flag') => {
    setBusy(id)
    try {
      await reviewProfile(token, id, decision)
      await load()
    } catch (e) {
      onError(apiError(e))
    } finally {
      setBusy(null)
    }
  }

  return (
    <section className="table-card">
      <div className="section-head">
        <div>
          <span className="eyebrow">MODERATION QUEUE</span>
          <h1>Pending Profile Approvals</h1>
          <p>{profiles?.total || 0} profile(s) awaiting verification</p>
        </div>
      </div>
      <div className="table-wrap" style={{ marginTop: 20 }}>
        <table>
          <thead>
            <tr>
              <th>MEMBER</th>
              <th>COMMUNITY</th>
              <th>LOCATION</th>
              <th>CREATED DATE</th>
              <th>ACTIONS</th>
            </tr>
          </thead>
          <tbody>
            {(profiles?.items || []).map(p => (
              <tr key={p.id}>
                <td>
                  <b>{p.full_name}</b>
                  <small>{p.email || p.mobile || 'No contact'}</small>
                </td>
                <td>{p.religion || '—'}<small>{p.caste || p.community || 'Not specified'}</small></td>
                <td>{p.district || p.city || '—'}</td>
                <td>{new Date(p.created_at).toLocaleDateString()}</td>
                <td>
                  <div className="row-actions">
                    <button title="Approve" disabled={busy === p.id} onClick={() => review(p.id, 'approve')}>
                      <Check size={16} /> Approve
                    </button>
                    <button title="Flag" disabled={busy === p.id} onClick={() => review(p.id, 'flag')}>
                      <ShieldCheck size={16} /> Flag
                    </button>
                    <button title="Reject" className="danger-btn" disabled={busy === p.id} onClick={() => review(p.id, 'reject')}>
                      <X size={16} /> Reject
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!profiles?.items.length && <div className="empty">Verification queue is clean! No pending profiles.</div>}
      </div>
    </section>
  )
}

/* 4. SUBSCRIPTION PLANS VIEW */
function SubscriptionPlansView({ token, onError }: { token: string; onError: (msg: string) => void }) {
  const [plans, setPlans] = useState<SubscriptionPlanItem[]>([])
  const [showAddModal, setShowAddModal] = useState(false)
  const [editingPlan, setEditingPlan] = useState<SubscriptionPlanItem | null>(null)

  const load = async () => {
    try {
      const data = await getSubscriptionPlans(token)
      setPlans(data)
    } catch (e) {
      onError(apiError(e))
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleDeletePlan = async (id: number) => {
    if (!confirm('Are you sure you want to delete this subscription plan?')) return
    try {
      await deleteSubscriptionPlan(token, id)
      await load()
    } catch (e) {
      onError(apiError(e))
    }
  }

  return (
    <section className="table-card">
      <div className="section-head">
        <div>
          <span className="eyebrow">MONETIZATION & PACKAGES</span>
          <h1>Membership Subscription Plans</h1>
          <p>Customize subscription plans, pricing, contact unlock limits, and features dynamically from website.</p>
        </div>
        <button className="primary" onClick={() => setShowAddModal(true)}>
          <Plus size={16} /> Add Subscription Plan
        </button>
      </div>

      <div className="plans-grid">
        {plans.map(p => (
          <div className={`plan-card ${p.is_popular ? 'popular' : ''}`} key={p.id}>
            {p.badge_text && <span className="badge-tag">{p.badge_text}</span>}
            <h3>{p.name}</h3>
            <div className="price">{p.price_str}</div>
            <div className="duration">Duration: {p.duration_str}</div>
            <p style={{ fontSize: 13, color: '#6d7d74', minHeight: 40 }}>{p.description}</p>

            <ul>
              <li><Check size={14} /> Contact Unlock Limit: {p.contact_unlock_limit}</li>
              <li><Check size={14} /> Daily Interest Limit: {p.interest_limit}</li>
              {(p.features || []).map((f, i) => (
                <li key={i}><Check size={14} /> {f}</li>
              ))}
            </ul>

            <div className="card-actions">
              <button className="secondary" onClick={() => setEditingPlan(p)}>
                <Edit2 size={14} /> Edit
              </button>
              <button className="danger" onClick={() => handleDeletePlan(p.id)}>
                <Trash2 size={14} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {(showAddModal || editingPlan) && (
        <PlanFormModal
          plan={editingPlan}
          token={token}
          onClose={() => { setShowAddModal(false); setEditingPlan(null) }}
          onSaved={() => { setShowAddModal(false); setEditingPlan(null); load() }}
          onError={onError}
        />
      )}
    </section>
  )
}

/* 5. INDIVIDUAL PROFILE UNLOCKS VIEW */
function ProfileUnlocksView({ token, onError }: { token: string; onError: (msg: string) => void }) {
  const [purchases, setPurchases] = useState<ProfileUnlockPurchase[]>([])

  const load = async () => {
    try {
      const data = await getProfilePurchases(token)
      setPurchases(data)
    } catch (e) {
      onError(apiError(e))
    }
  }

  useEffect(() => {
    load()
  }, [])

  return (
    <section className="table-card">
      <div className="section-head">
        <div>
          <span className="eyebrow">PAY-PER-PROFILE TRANSACTIONS</span>
          <h1>Individual Profile View Unlocks</h1>
          <p>Track all pay-per-profile viewing purchases and individual member unlocks.</p>
        </div>
      </div>

      <div className="table-wrap" style={{ marginTop: 20 }}>
        <table>
          <thead>
            <tr>
              <th>TRANSACTION ID</th>
              <th>BUYER PROFILE ID</th>
              <th>TARGET PROFILE ID</th>
              <th>AMOUNT</th>
              <th>REFERENCE</th>
              <th>STATUS</th>
              <th>DATE</th>
            </tr>
          </thead>
          <tbody>
            {purchases.map(p => (
              <tr key={p.id}>
                <td>#TXN-{p.id.toString().padStart(6, '0')}</td>
                <td>Buyer Profile #{p.buyer_profile_id}</td>
                <td>Target Profile #{p.target_profile_id}</td>
                <td>₹{(p.amount_paise / 100).toFixed(2)}</td>
                <td><code>{p.payment_reference}</code></td>
                <td><span className="status approved">{p.status}</span></td>
                <td>{new Date(p.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {!purchases.length && <div className="empty">No individual profile unlock transactions recorded yet.</div>}
      </div>
    </section>
  )
}

/* 6. MASTER DATA DROPDOWNS VIEW */
function MasterDataView({ token, onError }: { token: string; onError: (msg: string) => void }) {
  const [masterMap, setMasterMap] = useState<MasterCategoryMap>({})
  const [activeCategory, setActiveCategory] = useState<string>('caste')
  const [showAddModal, setShowAddModal] = useState(false)

  // New item states
  const [newLabel, setNewLabel] = useState('')
  const [newOrder, setNewOrder] = useState('1')

  const categories = [
    ['caste', 'Castes / Communities'],
    ['religion', 'Religions'],
    ['rasi', 'Rasi (12 Zodiacs)'],
    ['nakshatra', 'Nakshatra (27 Stars)'],
    ['lagnam', 'Lagnam List'],
    ['dosham', 'Dosham Options'],
    ['district', 'TN Districts'],
    ['education', 'Education Levels'],
    ['occupation', 'Occupation Categories'],
    ['income', 'Annual Incomes'],
    ['family_value', 'Family Values'],
    ['food_habit', 'Food Habits'],
    ['marital_status', 'Marital Status'],
  ] as const

  const load = async () => {
    try {
      const data = await getMasterDropdowns(token)
      setMasterMap(data)
    } catch (e) {
      onError(apiError(e))
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleAddItem = async () => {
    if (!newLabel) return
    const code = newLabel.toLowerCase().replace(/[^a-z0-9]/g, '_')
    try {
      await addMasterItem(token, activeCategory, code, newLabel, parseInt(newOrder) || 1)
      setNewLabel('')
      setShowAddModal(false)
      await load()
    } catch (e) {
      onError(apiError(e))
    }
  }

  const handleDeleteItem = async (id: number) => {
    if (!confirm('Delete this dropdown master item?')) return
    try {
      await deleteMasterItem(token, id)
      await load()
    } catch (e) {
      onError(apiError(e))
    }
  }

  const currentItems = masterMap[activeCategory] || []

  return (
    <section className="table-card">
      <div className="section-head">
        <div>
          <span className="eyebrow">DYNAMIC LOOKUP MASTER</span>
          <h1>Master Dropdowns Management</h1>
          <p>Add, edit, update, or delete dropdown master values across the entire matrimony application.</p>
        </div>
        <button className="primary" onClick={() => setShowAddModal(true)}>
          <Plus size={16} /> Add Option Item
        </button>
      </div>

      {/* Category Tabs */}
      <div className="master-tabs">
        {categories.map(([cat, title]) => (
          <button
            key={cat}
            className={activeCategory === cat ? 'active' : ''}
            onClick={() => setActiveCategory(cat)}
          >
            {title} ({masterMap[cat]?.length || 0})
          </button>
        ))}
      </div>

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>LABEL VALUE</th>
              <th>SYSTEM CODE</th>
              <th>DISPLAY ORDER</th>
              <th>ACTIONS</th>
            </tr>
          </thead>
          <tbody>
            {currentItems.map(item => (
              <tr key={item.id}>
                <td>#{item.id}</td>
                <td><b>{item.label}</b></td>
                <td><code>{item.code}</code></td>
                <td>{item.display_order}</td>
                <td>
                  <button className="danger-btn" style={{ border: 0, background: 'none' }} onClick={() => handleDeleteItem(item.id)}>
                    <Trash2 size={16} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {!currentItems.length && <div className="empty">No master items configured for this category yet.</div>}
      </div>

      {showAddModal && (
        <div className="modal-overlay">
          <div className="modal-content" style={{ maxWidth: 440 }}>
            <div className="modal-head">
              <h2>Add Dropdown Option Item</h2>
              <button className="modal-close" onClick={() => setShowAddModal(false)}><X size={18} /></button>
            </div>
            <div style={{ display: 'grid', gap: 14 }}>
              <div className="form-group">
                <label>Category</label>
                <input value={categories.find(c => c[0] === activeCategory)?.[1] || activeCategory} disabled />
              </div>
              <div className="form-group">
                <label>Label Text</label>
                <input
                  placeholder="Enter dropdown option label text"
                  value={newLabel}
                  onChange={e => setNewLabel(e.target.value)}
                />
              </div>
              <div className="form-group">
                <label>Display Order</label>
                <input
                  type="number"
                  value={newOrder}
                  onChange={e => setNewOrder(e.target.value)}
                />
              </div>
            </div>
            <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end', marginTop: 20 }}>
              <button className="secondary" onClick={() => setShowAddModal(false)}>Cancel</button>
              <button className="primary" onClick={handleAddItem}>Save Option Item</button>
            </div>
          </div>
        </div>
      )}
    </section>
  )
}

/* 7. BUSINESS FLOW VIEW (EVENTS & ASTROLOGERS) */
function BusinessFlowView({ token, onError }: { token: string; onError: (msg: string) => void }) {
  const [tab, setTab] = useState<'events' | 'astrologers'>('events')
  const [events, setEvents] = useState<MatrimonyEvent[]>([])
  const [astrologers, setAstrologers] = useState<Astrologer[]>([])

  const load = async () => {
    try {
      const [eData, aData] = await Promise.all([getEvents(token), getAstrologers(token)])
      setEvents(eData)
      setAstrologers(aData)
    } catch (e) {
      onError(apiError(e))
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleDeleteEvent = async (id: number) => {
    if (!confirm('Delete this event?')) return
    try {
      await deleteEvent(token, id)
      await load()
    } catch (e) {
      onError(apiError(e))
    }
  }

  const handleDeleteAstrologer = async (id: number) => {
    if (!confirm('Delete this astrologer?')) return
    try {
      await deleteAstrologer(token, id)
      await load()
    } catch (e) {
      onError(apiError(e))
    }
  }

  return (
    <section className="table-card">
      <div className="section-head">
        <div>
          <span className="eyebrow">BUSINESS OPERATIONS</span>
          <h1>Events & Astrologer Consultations</h1>
          <p>Manage matrimony swayamvaram events and featured astrologers.</p>
        </div>
      </div>

      <div className="profile-tabs" style={{ marginTop: 20 }}>
        <button className={tab === 'events' ? 'active' : ''} onClick={() => setTab('events')}>
          Matrimony Events ({events.length})
        </button>
        <button className={tab === 'astrologers' ? 'active' : ''} onClick={() => setTab('astrologers')}>
          Astrologers ({astrologers.length})
        </button>
      </div>

      {tab === 'events' && (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>TITLE</th>
                <th>CATEGORY</th>
                <th>DATE & TIME</th>
                <th>VENUE & DISTRICT</th>
                <th>ENTRY FEE</th>
                <th>ACTIONS</th>
              </tr>
            </thead>
            <tbody>
              {events.map(ev => (
                <tr key={ev.id}>
                  <td><b>{ev.title}</b></td>
                  <td>{ev.category}</td>
                  <td>{ev.event_date}<small>{ev.event_time}</small></td>
                  <td>{ev.venue}<small>{ev.district}</small></td>
                  <td>₹{ev.entry_fee}</td>
                  <td>
                    <button className="danger-btn" style={{ border: 0, background: 'none' }} onClick={() => handleDeleteEvent(ev.id)}>
                      <Trash2 size={16} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!events.length && <div className="empty">No matrimony events scheduled.</div>}
        </div>
      )}

      {tab === 'astrologers' && (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>NAME</th>
                <th>TITLE</th>
                <th>EXPERIENCE</th>
                <th>RATING</th>
                <th>FEE / CONSULTATION</th>
                <th>ACTIONS</th>
              </tr>
            </thead>
            <tbody>
              {astrologers.map(a => (
                <tr key={a.id}>
                  <td><b>{a.name}</b></td>
                  <td>{a.title}</td>
                  <td>{a.experience_years} years</td>
                  <td>⭐ {a.rating} ({a.review_count} reviews)</td>
                  <td>₹{a.fee_per_consultation}</td>
                  <td>
                    <button className="danger-btn" style={{ border: 0, background: 'none' }} onClick={() => handleDeleteAstrologer(a.id)}>
                      <Trash2 size={16} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!astrologers.length && <div className="empty">No astrologers configured.</div>}
        </div>
      )}
    </section>
  )
}

/* 8. APP CONFIGURATION & FEATURE CONTROLS */
function ConfigurationView({ token, onError }: { token: string; onError: (msg: string) => void }) {
  const [config, setConfig] = useState<AppConfiguration | null>(null)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    getAppConfiguration(token).then(setConfig).catch(e => onError(apiError(e)))
  }, [token, onError])

  const features = (config?.items.features?.value || {}) as Record<string, boolean>

  async function save() {
    setSaving(true)
    try {
      const row = await updateAppConfiguration(token, 'features', features)
      setConfig(current => (current ? { ...current, items: { ...current.items, features: row } } : current))
      alert('Mobile Application feature toggles saved successfully!')
    } catch (e) {
      onError(apiError(e))
    } finally {
      setSaving(false)
    }
  }

  if (!config) return <section className="module">Loading application configuration…</section>

  return (
    <section className="table-card">
      <div className="section-head">
        <div>
          <span className="eyebrow">REMOTE MOBILE APP CONTROL</span>
          <h1>Feature Toggles & Config</h1>
          <p>Changes are versioned and immediately pushed to the mobile app via remote configuration.</p>
        </div>
        <button className="primary" disabled={saving} onClick={save}>
          {saving ? 'Saving…' : 'Save Feature Changes'}
        </button>
      </div>

      <div className="feature-grid">
        {Object.entries(features).map(([key, enabled]) => (
          <label className="feature" key={key}>
            <span>
              <b>{label(key)}</b>
              <small>{enabled ? 'Enabled in mobile app' : 'Hidden from mobile app'}</small>
            </span>
            <input
              type="checkbox"
              checked={enabled}
              onChange={e =>
                setConfig(current =>
                  current
                    ? {
                        ...current,
                        items: {
                          ...current.items,
                          features: { ...current.items.features, value: { ...features, [key]: e.target.checked } },
                        },
                      }
                    : current
                )
              }
            />
          </label>
        ))}
      </div>
      <p className="config-version">Current configuration version: {config.items.features?.version || 0}</p>
    </section>
  )
}

/* FULL PROFILE DETAIL MODAL COMPONENT */
function FullProfileModal({ profile, onClose, onEdit }: { profile: Profile; onClose: () => void; onEdit: () => void }) {
  const [tab, setTab] = useState<'overview' | 'personal' | 'career' | 'horoscope' | 'media'>('overview')

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <div className="modal-head">
          <h2>Full Member Profile View</h2>
          <button className="modal-close" onClick={onClose}><X size={20} /></button>
        </div>

        <div className="profile-banner">
          <img
            src={profile.profile_photo || 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&q=80&w=400'}
            alt={profile.full_name}
          />
          <div className="profile-banner-info">
            <h3>{profile.full_name}</h3>
            <p><b>{profile.matrimony_id || `MMTM-${profile.id}`}</b> · {profile.gender || 'Bride'}, {profile.age || '—'} yrs · {profile.marital_status || 'Never Married'}</p>
            <p>{profile.religion} · {profile.caste || profile.community || 'Not specified'} · {profile.district || profile.city || 'Tamil Nadu'}</p>
            <div style={{ marginTop: 8, display: 'flex', gap: 8 }}>
              <span className="plan">{label(profile.subscription_tier)} Plan</span>
              <span className={`status ${profile.verification_status}`}>{profile.verification_status}</span>
            </div>
          </div>
          <button className="secondary" style={{ marginLeft: 'auto' }} onClick={onEdit}>
            <Edit2 size={16} /> Edit Profile
          </button>
        </div>

        <div className="profile-tabs">
          <button className={tab === 'overview' ? 'active' : ''} onClick={() => setTab('overview')}>Overview</button>
          <button className={tab === 'personal' ? 'active' : ''} onClick={() => setTab('personal')}>Personal & Family</button>
          <button className={tab === 'career' ? 'active' : ''} onClick={() => setTab('career')}>Career & Location</button>
          <button className={tab === 'horoscope' ? 'active' : ''} onClick={() => setTab('horoscope')}>Horoscope & Porutham</button>
          <button className={tab === 'media' ? 'active' : ''} onClick={() => setTab('media')}>Media & Lifestyle</button>
        </div>

        {tab === 'overview' && (
          <div className="detail-grid">
            <div className="detail-item"><small>Full Name</small><strong>{profile.full_name}</strong></div>
            <div className="detail-item"><small>Gender</small><strong>{profile.gender || 'Bride'}</strong></div>
            <div className="detail-item"><small>Mobile Contact</small><strong>{profile.mobile || 'Not provided'}</strong></div>
            <div className="detail-item"><small>Email Address</small><strong>{profile.email || 'Not provided'}</strong></div>
            <div className="detail-item"><small>Religion & Caste</small><strong>{profile.religion} - {profile.caste || profile.community}</strong></div>
            <div className="detail-item"><small>Education & Profession</small><strong>{profile.education} · {profile.profession}</strong></div>
            <div className="detail-item"><small>Native District</small><strong>{profile.native_district || profile.district || 'Tamil Nadu'}</strong></div>
            <div className="detail-item"><small>Annual Income</small><strong>{profile.annual_income || 'Not disclosed'}</strong></div>
            <div className="detail-item" style={{ gridColumn: '1 / -1' }}>
              <small>About Profile</small>
              <p style={{ margin: '4px 0', color: '#334139' }}>{profile.about_me || 'No description provided.'}</p>
            </div>
          </div>
        )}

        {tab === 'personal' && (
          <div className="detail-grid">
            <div className="detail-item"><small>Mother Tongue</small><strong>{profile.mother_tongue || 'Tamil'}</strong></div>
            <div className="detail-item"><small>Created By</small><strong>{profile.profile_created_by || 'Self'}</strong></div>
            <div className="detail-item"><small>Father Name & Profession</small><strong>{profile.father_name || '—'} ({profile.father_occupation || '—'})</strong></div>
            <div className="detail-item"><small>Mother Name & Profession</small><strong>{profile.mother_name || '—'} ({profile.mother_occupation || '—'})</strong></div>
            <div className="detail-item"><small>Brothers / Sisters</small><strong>{profile.brothers_count || 0} Brother(s) / {profile.sisters_count || 0} Sister(s)</strong></div>
            <div className="detail-item"><small>Family Type & Status</small><strong>{profile.family_type || 'Nuclear'} · {profile.family_status || 'Upper Middle Class'}</strong></div>
          </div>
        )}

        {tab === 'career' && (
          <div className="detail-grid">
            <div className="detail-item"><small>College / University</small><strong>{profile.college || '—'}</strong></div>
            <div className="detail-item"><small>Company Name</small><strong>{profile.company || '—'}</strong></div>
            <div className="detail-item"><small>Employment Type</small><strong>{profile.employment_type || 'Full Time'}</strong></div>
            <div className="detail-item"><small>Work Location</small><strong>{profile.work_location || profile.district || 'Tamil Nadu'}</strong></div>
            <div className="detail-item"><small>Native Place / Taluk</small><strong>{profile.native_place || '—'} ({profile.taluk || '—'})</strong></div>
            <div className="detail-item"><small>Current Location</small><strong>{profile.current_location || profile.city || 'Tamil Nadu'}</strong></div>
          </div>
        )}

        {tab === 'horoscope' && (
          <div className="detail-grid">
            <div className="detail-item"><small>Rasi (Zodiac)</small><strong>{profile.rasi || 'Not specified'}</strong></div>
            <div className="detail-item"><small>Nakshatra (Star)</small><strong>{profile.nakshatra || 'Not specified'}</strong></div>
            <div className="detail-item"><small>Padham & Lagnam</small><strong>{profile.padham || '1st Padham'} · {profile.lagnam || 'Mesham'}</strong></div>
            <div className="detail-item"><small>Dosham Status</small><strong>{profile.dosham || 'No Dosham'}</strong></div>
            <div className="detail-item"><small>Birth Time & Place</small><strong>{profile.birth_time || '—'} at {profile.birth_place || '—'}</strong></div>
            <div className="detail-item"><small>Compatibility Match Score</small><strong>{profile.compatibility_percentage || 85}% Porutham Match</strong></div>
          </div>
        )}

        {tab === 'media' && (
          <div className="detail-grid">
            <div className="detail-item"><small>Food Habits</small><strong>{profile.food_habits || 'Vegetarian'}</strong></div>
            <div className="detail-item"><small>Smoking / Drinking</small><strong>Smoking: {profile.smoking_habits || 'No'} · Drinking: {profile.drinking_habits || 'No'}</strong></div>
            <div className="detail-item" style={{ gridColumn: '1 / -1' }}>
              <small>Photo Gallery</small>
              <div style={{ display: 'flex', gap: 10, marginTop: 8, flexWrap: 'wrap' }}>
                {(profile.photos_list || [profile.profile_photo]).filter(Boolean).map((url, i) => (
                  <img key={i} src={url!} alt="profile" style={{ width: 80, height: 80, borderRadius: 8, objectFit: 'cover', border: '1px solid #ddd' }} />
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

/* PROFILE FORM MODAL (ADD / EDIT) */
function ProfileFormModal({ title, profile, token, onClose, onSaved, onError }: { title: string; profile?: Profile; token: string; onClose: () => void; onSaved: () => void; onError: (msg: string) => void }) {
  const [formData, setFormData] = useState<Partial<Profile>>(
    profile || {
      full_name: '',
      gender: 'Bride',
      religion: 'Hindu',
      marital_status: 'Never Married',
      mother_tongue: 'Tamil',
      profile_created_by: 'Self',
      subscription_tier: 'free',
      verification_status: 'approved',
      is_active: true,
      is_verified: true,
    }
  )
  const [saving, setSaving] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    try {
      if (profile?.id) {
        await updateProfile(token, profile.id, formData)
      } else {
        await createProfile(token, formData)
      }
      onSaved()
    } catch (err) {
      onError(apiError(err))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <div className="modal-head">
          <h2>{title}</h2>
          <button className="modal-close" onClick={onClose}><X size={20} /></button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="form-group">
              <label>Full Name *</label>
              <input required value={formData.full_name || ''} onChange={e => setFormData({ ...formData, full_name: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Gender *</label>
              <select value={formData.gender || 'Bride'} onChange={e => setFormData({ ...formData, gender: e.target.value })}>
                <option value="Bride">Bride (Female)</option>
                <option value="Groom">Groom (Male)</option>
              </select>
            </div>
            <div className="form-group">
              <label>Mobile Number</label>
              <input value={formData.mobile || ''} onChange={e => setFormData({ ...formData, mobile: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Email Address</label>
              <input type="email" value={formData.email || ''} onChange={e => setFormData({ ...formData, email: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Age</label>
              <input type="number" value={formData.age || ''} onChange={e => setFormData({ ...formData, age: parseInt(e.target.value) || undefined })} />
            </div>
            <div className="form-group">
              <label>Religion</label>
              <select value={formData.religion || 'Hindu'} onChange={e => setFormData({ ...formData, religion: e.target.value })}>
                <option value="Hindu">Hindu</option>
                <option value="Christian">Christian</option>
                <option value="Muslim">Muslim</option>
                <option value="Jain">Jain</option>
                <option value="Sikh">Sikh</option>
              </select>
            </div>
            <div className="form-group">
              <label>Caste / Community</label>
              <input value={formData.caste || formData.community || ''} onChange={e => setFormData({ ...formData, caste: e.target.value, community: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Native District</label>
              <input value={formData.native_district || formData.district || ''} onChange={e => setFormData({ ...formData, native_district: e.target.value, district: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Education</label>
              <input value={formData.education || ''} onChange={e => setFormData({ ...formData, education: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Profession</label>
              <input value={formData.profession || ''} onChange={e => setFormData({ ...formData, profession: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Annual Income</label>
              <input value={formData.annual_income || ''} onChange={e => setFormData({ ...formData, annual_income: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Subscription Plan Tier</label>
              <select value={formData.subscription_tier || 'free'} onChange={e => setFormData({ ...formData, subscription_tier: e.target.value })}>
                <option value="free">Free Starter</option>
                <option value="silver">Silver Classic</option>
                <option value="gold">Gold Premium</option>
                <option value="diamond">VIP Diamond</option>
              </select>
            </div>
            <div className="form-group">
              <label>Rasi (Zodiac)</label>
              <input value={formData.rasi || ''} onChange={e => setFormData({ ...formData, rasi: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Nakshatra (Star)</label>
              <input value={formData.nakshatra || ''} onChange={e => setFormData({ ...formData, nakshatra: e.target.value })} />
            </div>
            <div className="form-group full">
              <label>About Profile Description</label>
              <textarea value={formData.about_me || ''} onChange={e => setFormData({ ...formData, about_me: e.target.value })} />
            </div>
          </div>

          <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end', marginTop: 24 }}>
            <button type="button" className="secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="primary" disabled={saving}>{saving ? 'Saving Profile…' : 'Save Member Profile'}</button>
          </div>
        </form>
      </div>
    </div>
  )
}

/* PLAN FORM MODAL */
function PlanFormModal({ plan, token, onClose, onSaved, onError }: { plan?: SubscriptionPlanItem | null; token: string; onClose: () => void; onSaved: () => void; onError: (msg: string) => void }) {
  const [formData, setFormData] = useState<Partial<SubscriptionPlanItem>>(
    plan || {
      code: 'gold',
      name: '',
      price_str: '₹2,499',
      price_paise: 249900,
      duration_str: '3 Months',
      duration_days: 90,
      description: '',
      contact_unlock_limit: 25,
      interest_limit: 999,
      is_popular: false,
      badge_text: '',
      features: ['Send Unlimited Interests', 'Direct Contact Unlock'],
      is_active: true,
    }
  )
  const [saving, setSaving] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    try {
      if (plan?.id) {
        await updateSubscriptionPlan(token, plan.id, formData)
      } else {
        await createSubscriptionPlan(token, formData)
      }
      onSaved()
    } catch (err) {
      onError(apiError(err))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="modal-overlay">
      <div className="modal-content" style={{ maxWidth: 540 }}>
        <div className="modal-head">
          <h2>{plan ? 'Edit Subscription Plan' : 'Add Subscription Plan'}</h2>
          <button className="modal-close" onClick={onClose}><X size={20} /></button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <div className="form-group">
              <label>Plan Code</label>
              <input required value={formData.code || ''} onChange={e => setFormData({ ...formData, code: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Plan Name</label>
              <input required value={formData.name || ''} onChange={e => setFormData({ ...formData, name: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Price String (e.g. ₹2,499)</label>
              <input value={formData.price_str || ''} onChange={e => setFormData({ ...formData, price_str: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Duration String (e.g. 3 Months)</label>
              <input value={formData.duration_str || ''} onChange={e => setFormData({ ...formData, duration_str: e.target.value })} />
            </div>
            <div className="form-group">
              <label>Contact Unlock Limit</label>
              <input type="number" value={formData.contact_unlock_limit || 0} onChange={e => setFormData({ ...formData, contact_unlock_limit: parseInt(e.target.value) || 0 })} />
            </div>
            <div className="form-group">
              <label>Badge Text (e.g. POPULAR)</label>
              <input value={formData.badge_text || ''} onChange={e => setFormData({ ...formData, badge_text: e.target.value })} />
            </div>
            <div className="form-group full">
              <label>Plan Description</label>
              <textarea value={formData.description || ''} onChange={e => setFormData({ ...formData, description: e.target.value })} />
            </div>
          </div>

          <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end', marginTop: 24 }}>
            <button type="button" className="secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="primary" disabled={saving}>{saving ? 'Saving…' : 'Save Subscription Plan'}</button>
          </div>
        </form>
      </div>
    </div>
  )
}
