-- 업무 요청 알림 중복 없애기: 업무 요청(req_kind 있음)은 gw_tr_task가 받는 사람·요청한 사람에게 알린다.
-- gw_tasks_notify는 같은 사람에게 한 번 더 보내던 것을 빼고, 지켜보는 사람(gw_task_watchers)에게만 보낸다. 지금 고래웨어에도 똑같이 적용된다.
-- 되돌리기: 아래 원래 정의(파일 끝 주석)로 create or replace
create or replace function public.gw_tasks_notify() returns trigger language plpgsql security definer set search_path to 'public' as $function$
declare actor text:=coalesce(nullif(current_setting('gw.actor',true),''),case when tg_op='INSERT' then new.created_by end); own text:=nullif(trim(new.owner),''); rq text; isreq boolean:=new.req_kind is not null;
begin
  if coalesce(new.status,'')='숨김' then return new; end if;
  if tg_op='INSERT' then
    perform gw_notify(case when isreq then gw_task_watchers() else array_remove(array[own],null)||gw_task_watchers() end,'할 일',
      case when new.req_kind is not null then new.req_kind||' · '||coalesce(own,'담당 미정') when own is null then '새 요청 · 담당 미정' else '새 할 일 · '||own end,
      coalesce(new.requester,new.created_by,'')||': '||new.title,'#/tasks/'||new.id,'hello',actor);
  else
    if own is not null and own is distinct from nullif(trim(old.owner),'') then
      perform gw_notify(array[own],'할 일','할 일을 맡았어요',coalesce(actor,'')||': '||new.title,'#/tasks/'||new.id,'hello',actor);
    end if;
    if new.status='완료' and old.status is distinct from '완료' then
      rq:=nullif(new.requester,'');
      if rq='반복 업무' then rq:=coalesce(own,(select created_by from gw_routines where id=new.routine_id)); end if;
      if isreq and new.req_status='수락' then rq:=null; end if;
      perform gw_notify(array_remove(array[rq],null)||gw_task_watchers(),'할 일','요청한 일이 끝났어요',new.title||coalesce(' · '||nullif(left(new.memo,120),''),''),'#/tasks/'||new.id,'cheer',actor);
    end if;
  end if;
  return new;
end $function$;
