import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { App } from 'antd';
import { authorizedRequest } from '../auth/session';

export interface Collection {
  stopped: boolean;
  agent_online: boolean;
  agent_collecting: boolean;
}

const KEY = ['collection'];

/** The agent needs a few seconds to notice the button. */
export const isChanging = (c: Collection) => c.agent_online && c.agent_collecting === c.stopped;

/** hurry: somebody waits for the computer right now */
export function useCollection(hurry = false) {
  return useQuery({
    queryKey: KEY,
    queryFn: () => authorizedRequest<Collection>('/me/collection'),
    refetchInterval: ({ state }) =>
      hurry || (state.data && isChanging(state.data)) ? 1000 : 10_000,
  });
}

export function useSetStopped() {
  const client = useQueryClient();
  const { message } = App.useApp();
  return useMutation({
    mutationFn: async (stopped: boolean) => {
      await client.cancelQueries({ queryKey: KEY });
      return authorizedRequest<Collection>('/me/collection', 'PUT', { stopped });
    },
    onSuccess: (state) => client.setQueryData(KEY, state),
    onError: () => message.error('Nothing has changed: the server does not answer. Try again.'),
  });
}
