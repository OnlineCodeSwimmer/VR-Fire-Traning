using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

public class ContrabandChecker : MonoBehaviour
{
    //Room Item List
    private List<(XRGrabInteractable grab, Rigidbody body)> items = new List<(XRGrabInteractable, Rigidbody)>();
    private readonly List<(XRGrabInteractable grab, Rigidbody body, Transform point)> normalItems = new List<(XRGrabInteractable, Rigidbody, Transform)>();

    //Checking Varible
    [Header("Checking Varible")]
    public BoxCollider checkArea;
    private bool completed;
    private List<XRGrabInteractable> correctItemsInBox = new List<XRGrabInteractable>();

    //SFX
    private AudioSource audioSource; 
    public AudioClip correctClip; 
    public AudioClip wrongClip; 

    //UI Component
    public GuideUI guideUI;
    public GuideUI challengeGuideUI;



    public void Awake()
    {
        audioSource= GetComponent<AudioSource>();
    }

    public void RegisterContraband(GameObject item)//Record all items generated in the room
    {
        items.Add((item.GetComponent<XRGrabInteractable>(), item.GetComponent<Rigidbody>())); 
    }

    public void RegisterNormal(GameObject item, Transform point)
    {
        normalItems.Add((item.GetComponent<XRGrabInteractable>(), item.GetComponent<Rigidbody>(), point));
    }

    private void FixedUpdate()
    {
        CheckBox();
    }



    private void CheckBox()
    {
        Bounds box = new Bounds(checkArea.center, checkArea.size);

        foreach (var item in normalItems)
        {
            if (!item.grab.enabled || !IsReleasedInBox(item.grab, item.body, box)) continue;

            GameManager.instance.wrongCount++; //Record misplaced times
            StartCoroutine(FadeAndReturn(item.grab, item.body, item.point)); //Make misplaced items fade out gradually
            AudioManager.instance.PlaySFX(audioSource, wrongClip);
        }

        CheckCompletion(box);
    }

    private void CheckCompletion(Bounds box)
    {
        if (completed || items.Count == 0) return;

        bool allInBox = true;

        foreach (var item in items)
        {
            if (!IsReleasedInBox(item.grab, item.body, box))
            {
                correctItemsInBox.Remove(item.grab); 
                allInBox = false;
                continue;
            }

            if (correctItemsInBox.Contains(item.grab)) continue; 
            correctItemsInBox.Add(item.grab); 
            AudioManager.instance.PlaySFX(audioSource, correctClip); 
        }

        if (allInBox)
        {
            CompleteCheck(); // Share the completion path with the editor shortcut.
        }
    }

#if UNITY_EDITOR
    [ContextMenu("Test Pass Contraband Check")]
    private void TestPassContrabandCheck()
    {
        if (Application.isPlaying && !completed) CompleteCheck();
    }
#endif

    private void CompleteCheck()
    {
        completed = true;

         //UI need to checking task finish
         guideUI.FinishContrabandCheck();
         challengeGuideUI.FinishContrabandCheck();

        // Removed the successful contraband check log.
    }


    private bool IsReleasedInBox(XRGrabInteractable grab, Rigidbody body, Bounds box)
    {
        if (grab.isSelected || !body.gameObject.activeInHierarchy) return false;

        Vector3 center = checkArea.transform.InverseTransformPoint(body.worldCenterOfMass);
        return box.Contains(center);
    }

    private IEnumerator FadeAndReturn(XRGrabInteractable grab, Rigidbody body, Transform point)
    {
        grab.enabled = false;


        Transform item = body.transform;
        MeshRenderer[] parts = item.GetComponentsInChildren<MeshRenderer>();
        MaterialPropertyBlock block = new MaterialPropertyBlock();
        const float duration = 1f;

        //Make the item fade out
        for (float elapsed = 0f; ; elapsed += Time.deltaTime)
        {
            float alpha = 1f - Mathf.Clamp01(elapsed / duration);

            foreach (MeshRenderer part in parts)
            {
                Color color = part.sharedMaterial.color;
                color.a = alpha;
                part.GetPropertyBlock(block);
                block.SetColor("_BaseColor", color); 
                part.SetPropertyBlock(block);
            }

            yield return null;
            if (alpha == 0f) break; 
        }

        //Make faded items appear at the spawn point and restore transparency
        item.SetParent(point);
        item.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
        Physics.SyncTransforms();

        foreach (MeshRenderer part in parts)
        {
            part.GetPropertyBlock(block);
            block.SetColor("_BaseColor", part.sharedMaterial.color); 
            part.SetPropertyBlock(block);
        }

        grab.enabled = true;
    }

}
