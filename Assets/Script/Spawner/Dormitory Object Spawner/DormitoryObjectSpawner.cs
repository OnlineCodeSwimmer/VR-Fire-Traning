using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class DormitoryObjectSpawner : MonoBehaviour
{
    //Setting
    [Header("Setting")]
    public int minSpawnCount;
    public int contrabandChance;

    //Contraband and Normal Object
    [Header("Contraband and Normal Object")]
    public GameObject[] contrabandPrefabs;
    public GameObject[] normalPrefabs;

    //Contraband Box
    [Header("Contraband Box")]
    public ContrabandChecker contrabandBox;

    private void Start()
    {
        SpawnItems();
    }


    private void SpawnItems()
    {
        List<Transform> points = new List<Transform>();

        foreach (Transform point in transform)
        {
            points.Add(point);
        }

        int count = Random.Range(minSpawnCount, points.Count + 1);

        for (int i = 0; i < count; i++)
        {
            int index = Random.Range(0, points.Count);
            Transform point = points[index];
            points.RemoveAt(index);

            //Must generate a prohibited item
            bool isContraband = i == 0 || Random.Range(0, 100) < contrabandChance;
            GameObject[] prefabs = isContraband ? contrabandPrefabs : normalPrefabs;
            GameObject prefab = prefabs[Random.Range(0, prefabs.Length)];
            GameObject item = PoolManager.instance.Get(prefab);

            item.transform.SetParent(point);
            item.transform.SetPositionAndRotation(point.position, point.rotation);

            //Make the contraband box record contrabands and normal
            if (isContraband)
            {
                contrabandBox.RegisterContraband(item);
            }
            else
            {
                contrabandBox.RegisterNormal(item, point);//Record the point for respawning at the spawn point
            }
        }
    }
}
