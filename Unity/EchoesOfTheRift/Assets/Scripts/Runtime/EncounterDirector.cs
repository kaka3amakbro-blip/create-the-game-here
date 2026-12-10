using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace EchoesOfTheRift
{
    public sealed class EncounterDirector : MonoBehaviour
    {
        private readonly List<EnemyBrain> waveEnemies = new List<EnemyBrain>();
        private Transform hero;
        private GameObject heroPrefab;
        private bool transitionPending;
        private bool victory;

        public int CurrentWave { get; private set; }
        public bool IsTransitioning => transitionPending;
        public bool IsVictory => victory;
        public string StatusLabel
        {
            get
            {
                if (victory) return "RIFT CHAMPION DEFEATED  •  AREA SECURED";
                if (transitionPending) return "WAVE CLEARED  •  NEXT ENCOUNTER INCOMING";
                switch (CurrentWave)
                {
                    case 1: return "RIFT HUNT  •  WAVE I";
                    case 2: return "THE BRUTES  •  WAVE II";
                    case 3: return "RIFT CHAMPION  •  FINAL BOSS";
                    default: return "PREPARING ENCOUNTER";
                }
            }
        }

        public void Initialize(Transform player, GameObject characterPrefab)
        {
            hero = player;
            heroPrefab = characterPrefab;
            CurrentWave = 1;
            SpawnCurrentWave();
            Debug.Log("ECHOES_ENCOUNTER_STARTED: wave 1, three archetypes.");
        }

        private void Update()
        {
            if (victory || transitionPending || waveEnemies.Count == 0) return;

            waveEnemies.RemoveAll(enemy => enemy == null);
            if (waveEnemies.Count > 0 && waveEnemies.All(enemy => enemy.IsDead))
                StartCoroutine(AdvanceWave());
        }

        private IEnumerator AdvanceWave()
        {
            transitionPending = true;
            Debug.Log("ECHOES_WAVE_CLEARED: " + CurrentWave);
            yield return new WaitForSecondsRealtime(3.2f);

            if (CurrentWave >= 3)
            {
                victory = true;
                Debug.Log("ECHOES_RIFT_CHAMPION_DEFEATED: encounter complete.");
                yield break;
            }

            CurrentWave++;
            SpawnCurrentWave();
            transitionPending = false;
        }

        private void SpawnCurrentWave()
        {
            waveEnemies.Clear();
            switch (CurrentWave)
            {
                case 1:
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(2.1f, 0f, 9f), EnemyArchetype.RiftStalker));
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(-4.6f, 0f, 13.2f), EnemyArchetype.RiftRavager));
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(5f, 0f, 17f), EnemyArchetype.RiftBrute));
                    break;

                case 2:
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(-4.2f, 0f, 10f), EnemyArchetype.RiftRavager));
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(4.2f, 0f, 11.5f), EnemyArchetype.RiftRavager));
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(0f, 0f, 17f), EnemyArchetype.RiftBrute));
                    break;

                case 3:
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(0f, 0f, 17f), EnemyArchetype.RiftChampion));
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(-5f, 0f, 11.5f), EnemyArchetype.RiftRavager));
                    waveEnemies.Add(RuntimeEnemyFactory.Spawn(heroPrefab, hero,
                        new Vector3(5f, 0f, 11.5f), EnemyArchetype.RiftRavager));
                    break;
            }

            Debug.Log("ECHOES_WAVE_SPAWNED: " + CurrentWave + ", enemies=" + waveEnemies.Count);
        }
    }
}
