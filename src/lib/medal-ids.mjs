let serial = 0;
export const nextMedalId = () => `rm${(serial += 1).toString(36)}`;
