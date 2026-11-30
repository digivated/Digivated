// Every Digivated profile is public. A profile shows anywhere once it has a display name;
// the old per-profile "public" switch is no longer read, so earlier private profiles are public too.
export const isPublicProfile = profile => Boolean(profile) && typeof profile === 'object'
  && typeof profile.name === 'string' && profile.name.trim().length > 0 && !profile.mergedInto;
