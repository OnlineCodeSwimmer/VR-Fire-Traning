using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

public class HandAnimation : MonoBehaviour
{
    public InputActionProperty pinchActionAnimation;
    public InputActionProperty gripActionAnimation;
    private Animator animator;

    private void Awake()
    {
        animator = GetComponent<Animator>();
    }
    void Update()
    {
        HandchAnimation();
    }

    //Control fist and thumb grip animations
    private void HandchAnimation()
    {
        animator.SetFloat("Trigger", pinchActionAnimation.action.ReadValue<float>());
        animator.SetFloat("Grip", gripActionAnimation.action.ReadValue<float>());

    }
}
