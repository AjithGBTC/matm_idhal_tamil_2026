import { FormEvent, useState } from 'react'
import { ArrowRight, HeartHandshake, LockKeyhole, Mail, ShieldCheck } from 'lucide-react'
import { apiError, AuthResponse, signIn } from './api'

export default function Login({onLogin}:{onLogin:(value:AuthResponse)=>void}) {
 const [email,setEmail]=useState(''); const [password,setPassword]=useState(''); const [error,setError]=useState(''); const [busy,setBusy]=useState(false)
 async function submit(e:FormEvent){e.preventDefault();setBusy(true);setError('');try{onLogin(await signIn(email,password))}catch(err){setError(apiError(err))}finally{setBusy(false)}}
 return <main className="login-page"><section className="login-panel"><div className="brand"><HeartHandshake/><span>MM TM <b>Matrimony</b></span></div><div className="login-intro"><span className="eyebrow"><ShieldCheck size={14}/> SECURE ADMIN ACCESS</span><h1>Welcome back</h1><p>Manage your community, approvals and member experience from one place.</p></div><form onSubmit={submit}><label>Email address<div className="input"><Mail size={17}/><input type="email" required value={email} onChange={e=>setEmail(e.target.value)} placeholder="admin@matrimony.in"/></div></label><label>Password<div className="input"><LockKeyhole size={17}/><input type="password" required value={password} onChange={e=>setPassword(e.target.value)} placeholder="Enter your password"/></div></label>{error&&<p className="error">{error}</p>}<button className="primary" disabled={busy}>{busy?'Signing in…':'Sign in'} <ArrowRight size={17}/></button></form></section></main>
}
