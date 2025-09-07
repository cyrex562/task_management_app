import React, { useState } from 'react';
import ModalPortal from './ModalPortal';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../../util/api';

interface RecurrenceRule {
  frequency: string;
  interval: number;
  by_weekday?: number[] | null;
  by_monthday?: number | null;
  by_setpos?: number | null;
  by_weekday_single?: number | null;
  by_month?: number | null;
}

const weekdays = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];

export default function RecurrenceModal({ taskId, onClose }: { taskId: number; onClose: () => void }) {
  const qc = useQueryClient();
  const { data: rule } = useQuery<RecurrenceRule | null>({ queryKey:['recurrence', taskId], queryFn: () => api.get(`/tasks/${taskId}/recurrence`).then(r=>r.data) });
  const [frequency, setFrequency] = useState(rule?.frequency || 'weekly');
  const [interval, setInterval] = useState(rule?.interval || 1);
  const [selectedWeekdays, setSelectedWeekdays] = useState<number[]>(rule?.by_weekday || []);
  const save = useMutation({ mutationFn: (body: any) => api.put(`/tasks/${taskId}/recurrence`, body).then(r=>r.data), onSuccess: () => { qc.invalidateQueries({queryKey:['recurrence', taskId]}); qc.invalidateQueries({queryKey:['task', taskId]}); onClose(); }});
  const remove = useMutation({ mutationFn: () => api.delete(`/tasks/${taskId}/recurrence`).then(()=>{}), onSuccess: () => { qc.invalidateQueries({queryKey:['recurrence', taskId]}); onClose(); }});

  const toggleWeekday = (i:number) => {
    setSelectedWeekdays(w => w.includes(i) ? w.filter(x=>x!==i) : [...w,i]);
  };

  const submit = (e:React.FormEvent) => {
    e.preventDefault();
    const body: any = { frequency, interval };
    if (frequency === 'weekly') body.by_weekday = selectedWeekdays;
    save.mutate(body);
  };

  return (
    <ModalPortal>
      <div style={backdrop} onClick={onClose}>
        <div style={modal} onClick={e=>e.stopPropagation()}>
          <h2>Recurrence</h2>
          <form onSubmit={submit} style={{display:'flex', flexDirection:'column', gap:'.75rem'}}>
            <label>Frequency
              <select value={frequency} onChange={e=>setFrequency(e.target.value)}>
                <option value="daily">Daily</option>
                <option value="weekly">Weekly</option>
                <option value="monthly">Monthly (basic)</option>
                <option value="yearly">Yearly</option>
              </select>
            </label>
            <label>Interval <input type="number" min={1} value={interval} onChange={e=>setInterval(Number(e.target.value)||1)} /></label>
            {frequency==='weekly' && (
              <div>
                <div>Weekdays:</div>
                <div style={{display:'flex', gap:'.25rem'}}>
                  {weekdays.map((w,i)=>(
                    <button type="button" key={i} onClick={()=>toggleWeekday(i)} style={{padding:'.25rem .5rem', background:selectedWeekdays.includes(i)?'#333':'#ddd', color:selectedWeekdays.includes(i)?'#fff':'#000'}}>{w}</button>
                  ))}
                </div>
              </div>
            )}
            <div style={{display:'flex', gap:'.5rem'}}>
              <button type="submit">Save</button>
              {rule && <button type="button" onClick={()=>remove.mutate()} style={{marginLeft:'auto'}}>Remove</button>}
              <button type="button" onClick={onClose}>Close</button>
            </div>
          </form>
        </div>
      </div>
    </ModalPortal>
  );
}

const backdrop: React.CSSProperties = {position:'fixed', inset:0, background:'rgba(0,0,0,.4)', display:'flex', justifyContent:'center', alignItems:'center'};
const modal: React.CSSProperties = {background:'#fff', padding:'1rem', borderRadius:8, width:420, maxWidth:'95%'};
