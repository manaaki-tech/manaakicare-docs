import React from 'react';
import { useTerminology } from '@site/src/lib/terminology/TerminologyContext';
import defaultTerminology from '@site/src/lib/terminology/default.json';

interface TermProps {
	/** Key into the terminology map, e.g. "referral", "serviceUser" */
	path: string;
	/** If true, use the plural form (after the | separator) */
	plural?: boolean;
	/** If true, lower-case each word (acronyms stay), as the app does mid-sentence */
	lower?: boolean;
}

export default function Term({ path, plural = false, lower = false }: TermProps) {
	const { t } = useTerminology();
	const raw = t[path] ?? defaultTerminology[path] ?? path;
	const parts = raw.split('|');
	const value = plural && parts.length > 1 ? parts[1] : parts[0];
	if (!lower) return <span>{value}</span>;
	const lowered = value
		.split(' ')
		.map((w) => (w.slice(1) === w.slice(1).toLowerCase() ? w.charAt(0).toLowerCase() + w.slice(1) : w))
		.join(' ');
	return <span>{lowered}</span>;
}
