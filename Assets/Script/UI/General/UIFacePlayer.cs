using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class UIFacePlayer : MonoBehaviour
{
   public Transform playerHead;

    private void LateUpdate()
    {

        Vector3 direction = transform.position - playerHead.position;
        direction.y = 0f;

        if (direction.sqrMagnitude < 0.0001f) return; //Keep the current facing direction when the player overlaps horizontally with the UI

        transform.rotation = Quaternion.LookRotation(direction, Vector3.up);
    }
}
