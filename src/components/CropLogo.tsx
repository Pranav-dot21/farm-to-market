export default function CropLogo({size=48}:{size?:number}) {
 return <svg width={size} height={size} viewBox="0 0 64 64" fill="none" aria-hidden="true"><rect width="64" height="64" rx="16" fill="#174D3A"/><path d="M12 48Q32 36 52 48M14 54Q32 43 50 54" stroke="#86BFA0" strokeWidth="3" strokeLinecap="round"/><path d="M32 45V14" stroke="#F3D276" strokeWidth="3" strokeLinecap="round"/><path d="M31 23C20 24 19 15 22 12C29 13 32 17 31 23ZM33 29C44 30 45 21 42 18C35 19 32 23 33 29ZM31 35C20 36 19 27 22 24C29 25 32 29 31 35ZM33 41C44 42 45 33 42 30C35 31 32 35 33 41Z" fill="#F3D276"/></svg>;
}
